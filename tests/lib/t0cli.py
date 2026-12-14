"""T0/scripts/alespec-cli — the project's command line (`./alespec`, `alespec_cli.py`), without tokens.

The cases call the wrapper (`./alespec …`) in the root of a fresh install, the way a developer does:
they measure the exit code, the project language and the suggested command. The wrapper's own
branches (no Python, no installed platform) run with a narrowed `PATH` or in an empty dir.
"""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from .cases import Result
from .config import ROOT
from .t0scripts import GIT_ENV, done, expect, git

CLI_SRC = ROOT / "prompts" / "cli"


def install(ctx, project_lang="hu", platform="claude", sub="proj", prompt_lang=None, extra=()):
    """A fresh install (in a git repository, with a `main` branch); returns (path, error text or None)."""
    from . import layout
    from .matrix import Combo
    dest = ctx.workdir / sub
    dest.mkdir(parents=True, exist_ok=True)
    if not (dest / ".git").exists():
        git(dest, "init", "-q", "-b", "main")
        (dest / "README.md").write_text("# demo\n", encoding="utf-8")
        git(dest, "add", "-A")
        git(dest, "commit", "-q", "-m", "init")
    res = layout.install(Combo(platform, prompt_lang or project_lang, project_lang), dest, extra_args=extra)
    if res.returncode != 0:
        return dest, f"the install failed (rc={res.returncode}): {(res.stdout + res.stderr)[-300:]}"
    return dest, None


def alespec(ctx, root, *args, env=None, timeout=120, entry="alespec"):
    full = dict(os.environ, **GIT_ENV)
    full["ALESPEC_NO_MODEL"] = "1"          # T0 never calls a real model; the model cases run with a stub
    full.update(env or {})
    full.pop("ALESPEC_PROJECT", None)
    return ctx.run([str(Path(root) / entry), *args], cwd=root, env=full, stdin_devnull=True, timeout=timeout)


def _help(ctx):
    """`./alespec help` in the project language, `exit 0`: the commands and the phase skills (the skill's
    name, not its dir's); an unknown command is `exit 2` with the list command; without arguments, the help."""
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    r = alespec(ctx, root, "help")
    expect(r, 0, "Parancsok:", "./alespec version", "./alespec gate", "/as-project-setup", "/as-write-spec",
           problems=problems, label="help (hu)")
    if "/as-00-project-setup" in r.stdout:
        problems.append("the help writes the skill's dir name, not the skill's name")
    r = alespec(ctx, root)
    expect(r, 0, "Parancsok:", problems=problems, label="without arguments")
    r = alespec(ctx, root, "nincs-ilyen")
    expect(r, 2, "Ismeretlen parancs: nincs-ilyen", "./alespec help", problems=problems, label="unknown command")
    en, err = install(ctx, "en", sub="proj-en")
    if err:
        return Result("fail", err)
    r = alespec(ctx, en, "help")
    expect(r, 0, "Commands:", "Phase and helper skills", problems=problems, label="help (en)")
    if "Parancsok" in r.stdout:
        problems.append("the help is Hungarian in the English project")
    return done(ctx, problems)


def _wrapper_branches(ctx):
    """The wrapper's branches: without Python one line with the action, `exit 2` (in the project language);
    without an installed platform `exit 2` with the installer command; both wrappers are byte-identical to
    the source."""
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    for name in ("alespec", "alespec.ps1"):
        if (root / name).read_bytes() != (CLI_SRC / name).read_bytes():
            problems.append(f"the installed `{name}` differs from the source")
    if not os.access(root / "alespec", os.X_OK):
        problems.append("`alespec` is not executable")
    tools = ctx.workdir / "bin"
    tools.mkdir()
    for tool in ("bash", "dirname", "grep", "env"):
        found = shutil.which(tool)
        if found:
            os.symlink(found, tools / tool)
    r = alespec(ctx, root, "help", env={"PATH": str(tools)})
    expect(r, 2, "Python 3.9", "./alespec help", problems=problems, label="without Python")
    if len([ln for ln in (r.stdout + r.stderr).splitlines() if ln.strip()]) != 1:
        problems.append(f"without Python not one line: {r.stdout + r.stderr!r}")
    empty = ctx.workdir / "empty"
    empty.mkdir()
    shutil.copy2(CLI_SRC / "alespec", empty / "alespec")
    r = alespec(ctx, empty, "help")
    expect(r, 2, "install.sh --platform", problems=problems, label="without platform")
    return done(ctx, problems)


def _level1(ctx):
    """The level-1 commands with one call each (`version`, `status`, `gate`, `export-doc`, `tls`), in the
    project language: the called script's exit code and output come back."""
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    r = alespec(ctx, root, "version")
    expect(r, 0, "ale-spec", "telepítve", problems=problems, label="version")
    r = alespec(ctx, root, "version", "--verify")
    expect(r, 0, "ép", problems=problems, label="version --verify")
    (root / "specs" / "cycle-01-demo").mkdir(parents=True)
    r = alespec(ctx, root, "status", "cycle-01-demo")
    expect(r, 0, "cycle-01-demo", problems=problems, label="status")
    r = alespec(ctx, root, "gate", "--skill", "write-spec")
    if r.returncode not in (0, 1) or "Traceback" in r.stdout + r.stderr:
        problems.append(f"gate: rc={r.returncode} — {(r.stdout + r.stderr)[-200:]}")
    r = alespec(ctx, root, "export-doc", "--help")
    expect(r, 0, "export-doc.py", problems=problems, label="export-doc --help")
    r = alespec(ctx, root, "tls", "--help")
    expect(r, 0, "--hosts", problems=problems, label="tls --help")
    return done(ctx, problems)


def _shared_file(ctx):
    """The two wrappers are shared framework files: installing a second platform sees no conflict (they are in
    both install records), after removing one platform the two files remain, after removing the last they do not."""
    from . import layout
    from .matrix import Combo
    import json
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    r = layout.install(Combo("cursor", "hu", "hu"), root)
    if r.returncode != 0:
        return Result("fail", f"installing the second platform failed: {(r.stdout + r.stderr)[-300:]}")
    for reg in (".claude/alespec-install.json", ".cursor/alespec-install.json"):
        files = json.loads((root / reg).read_text(encoding="utf-8")).get("files", {})
        for name in ("alespec", "alespec.ps1"):
            if name not in files:
                problems.append(f"`{name}` is not in the file list of `{reg}`")
    r = layout.install(Combo("cursor", "hu", "hu"), root, extra_args=("--uninstall",))
    if r.returncode != 0:
        problems.append(f"removing cursor failed: {(r.stdout + r.stderr)[-300:]}")
    for name in ("alespec", "alespec.ps1"):
        if not (root / name).is_file():
            problems.append(f"`{name}` disappeared after removing one platform")
    r = alespec(ctx, root, "help")
    expect(r, 0, "Parancsok:", problems=problems, label="help with the remaining platform")
    r = layout.install(Combo("claude", "hu", "hu"), root, extra_args=("--uninstall",))
    for name in ("alespec", "alespec.ps1"):
        if (root / name).exists():
            problems.append(f"`{name}` remained after removing the last platform")
    return done(ctx, problems)


# ── the plugin commands (`./alespec plugin …`) ──────────────────────────────────

FACTORY_CODES = ("agent", "command", "confluence-docbridge", "gitleaks", "jira", "knowledge-base", "mcp", "semgrep",
                 "sonar-local", "sonar-remote", "testmo", "trivy-fs", "webhook", "zap")

# one answers file per code (the `--yes` default for the other questions)
ANSWERS = {
    "agent": {"file:instructions": "Check that the changelog names the change.", "subagent": "low",
              "@run": "validate_scan"},
    "command": {"cmd": "true"},
    "confluence-docbridge": {"identifier": "ATLASSIAN", "use": "both",
                             "conventions:lld": ["https://x.atlassian.net/wiki/spaces/D/pages/1/LLD"],
                             "conventions:publish": "https://x.atlassian.net/wiki/spaces/D/pages/9/Docs"},
    "gitleaks": {},
    "jira": {"identifier": "ATLASSIAN", "role": "follow", "base_url": "https://x.atlassian.net",
             "project_key": "DEMO"},
    "knowledge-base": {"server": "atlassian", "tools": "searchConfluence", "@run": "spec_sources"},
    "mcp": {"file:instructions": "Check the changed API endpoints.", "server": "atlassian", "tools": ["getPage"],
            "@run": "validate_scan"},
    "semgrep": {"config": "p/ci"},
    "sonar-local": {},
    "sonar-remote": {"host": "sonar.example.com", "project_key": "demo"},
    "testmo": {"use": "both", "instance": "https://acme.testmo.net", "project_id": "12"},
    "trivy-fs": {},
    "webhook": {"@run": "after_merge"},
    "zap": {"target_url": "http://localhost:8080"},
}


def _with_codes(ctx, codes, sub="proj"):
    """A fresh install with the given plugin codes (`install-plugin.sh`); returns (path, error)."""
    root, err = install(ctx, "hu", sub=sub)
    if err:
        return root, err
    missing = [c for c in codes if not (root / ".claude" / "scripts" / "plugins" / c).is_dir()]
    if missing:
        r = ctx.run([str(ROOT / "install-plugin.sh"), *missing, "--path", str(root)], cwd=ROOT,
                    stdin_devnull=True, timeout=600)
        if r.returncode != 0:
            return root, f"install-plugin failed (rc={r.returncode}): {(r.stdout + r.stderr)[-300:]}"
    return root, None


def _cfg(root, name):
    import json
    return json.loads((root / ".alespec-plugins" / "instance" / name / "config.json").read_text(encoding="utf-8"))


def _answers_file(ctx, name, data):
    import json
    path = ctx.workdir / f"answers-{name}.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def _plugin_setup_all(ctx):
    """A `setup --answers … --yes` run for all 14 built-in codes: `exit 0`, the instances pass
    `plugin_loader.py show`, the tree has no faulty row; the `jira` "source and transition" answer gives
    three instances (read, transition with the map, Done after the merge) with the same secret names
    (E2); `confluence-docbridge` writes its own rows into the half-done `conventions.md`; no secret value
    anywhere."""
    problems = []
    root, err = _with_codes(ctx, FACTORY_CODES)
    if err:
        return Result("fail", err)
    for code in FACTORY_CODES:
        r = alespec(ctx, root, "plugin", "setup", code, "--answers", str(_answers_file(ctx, code, ANSWERS[code])),
                    "--yes", "--no-check")
        expect(r, 0, "✓", problems=problems, label=f"setup {code}")
    names = sorted(p.name for p in (root / ".alespec-plugins" / "instance").iterdir() if p.is_dir())
    if len(names) != 18:
        problems.append(f"18 instances expected, there are {len(names)}: {names}")
    for name in names:
        r = ctx.run(["python3", str(root / ".claude/scripts/plugin_loader.py"), "show", name], cwd=root,
                    stdin_devnull=True)
        if r.returncode != 0:
            problems.append(f"`show {name}` rc={r.returncode}: {(r.stdout + r.stderr)[-200:]}")
    r = alespec(ctx, root, "plugin", "list")
    if r.returncode != 0 or "✗" in r.stdout:
        problems.append(f"faulty row in the tree: {r.stdout[-400:]}")
    jira = [n for n in names if "-jira-" in n]
    if [n.split("-", 1)[1] for n in jira] != ["jira-read", "jira-move", "jira-done"]:
        problems.append(f"the `jira` instances: {jira}")
    else:
        read, move, done_ = (_cfg(root, n) for n in jira)
        s = [c["plugin_settings"] for c in (read, move, done_)]
        if {x["token_env"] for x in s} != {"ATLASSIAN_TOKEN"} or {x["user_env"] for x in s} != {"ATLASSIAN_USER"}:
            problems.append("the secret names of the `jira` instances are not the same")
        if s[0]["operation"] != "read" or s[1]["operation"] != "transition" or s[2]["transition"] != "Done":
            problems.append("the operations of the `jira` instances are wrong")
        if s[1]["transition_map"].get("after_create_pr") != "In Human Review" or s[2]["transition_map"] \
                or s[0]["transition_map"]:
            problems.append("the transition map is not only on the `jira-move` instance")
        if [e["point"] for e in done_["run"]] != ["after_merge"] or not s[2]["skip_in_ci"]:
            problems.append("the Done instance is not on `after_merge` with `skip_in_ci`")
    # before the project setup no `conventions.md` is made: each instance keeps its own lines in
    # `to-conventions.json` (the project setup writes them in — `plugin_conventions`)
    if (root / "conventions.md").exists():
        problems.append("a plugin setup wrote conventions.md (only the project setup makes it)")
    own = {}
    for f in sorted((root / ".alespec-plugins" / "instance").glob("*/to-conventions.json")):
        own.update(json.loads(f.read_text(encoding="utf-8"))["lines"])
    for kind, want in (("lld", ["https://x.atlassian.net/wiki/spaces/D/pages/1/LLD"]),
                       ("publish", ["https://x.atlassian.net/wiki/spaces/D/pages/9/Docs"])):
        if own.get(kind) != want:
            problems.append(f"the instances' `{kind}` line in to-conventions.json: {own.get(kind)!r}")
    for name in ("01-agent", "10-mcp"):
        if not (root / ".alespec-plugins" / "instance" / name / "instructions.md").is_file():
            problems.append(f"`{name}`: no `instructions.md`")
    if (root / ".alespec-secrets").exists() and any((root / ".alespec-secrets").iterdir()):
        text = "".join(f.read_text(encoding="utf-8") for f in (root / ".alespec-secrets").glob("*.env"))
        if re.search(r"^[A-Z_]+=\S", text, re.M):
            problems.append("a value got into the secrets file")
    return done(ctx, problems)


def _plugin_conventions_lines(ctx):
    """The instances' own `conventions.md` lines live in `to-conventions.json` (adam-demo: the docbridge LLD was
    only in conventions.md): a setup before the project setup makes no `conventions.md`; `plugin conventions`
    writes the missing lines; `update --set conventions:lld=…` rewrites the line at once; a hand-edited line is a
    conflict (`exit 1`, not rewritten) until `--prefer` decides (`conventions`: the instance takes it);
    `unset` empties the line no other instance gives (`—`)."""
    problems = []
    root, err = _with_codes(ctx, ("confluence-docbridge",))
    if err:
        return Result("fail", err)
    lld = "https://x.atlassian.net/wiki/spaces/D/pages/1/LLD"
    r = alespec(ctx, root, "plugin", "setup", "confluence-docbridge", "--answers",
                str(_answers_file(ctx, "dbl", ANSWERS["confluence-docbridge"])), "--yes", "--no-check")
    expect(r, 0, "to-conventions.json", problems=problems, label="setup")
    conv = root / "conventions.md"
    if conv.exists():
        problems.append("the plugin setup made conventions.md")
    conv.write_text("# Projekt konvenciók\n\n## Projekt referenciák\n\n- **LLD (Low Level Design):** —\n"
                    "- **API specifikáció / API leírók:** —\n", encoding="utf-8")
    r = alespec(ctx, root, "plugin", "conventions", "--check")
    expect(r, 1, "hiányzik", problems=problems, label="check missing")
    r = alespec(ctx, root, "plugin", "conventions")
    expect(r, 0, "LLD (Low Level Design)", problems=problems, label="fill")
    text = conv.read_text(encoding="utf-8")
    if f"- **LLD (Low Level Design):** {lld}" not in text \
            or "- **Generált dokumentumok a Confluence-ben:** https://x.atlassian.net/wiki/spaces/D/pages/9/Docs" \
            not in text or "API specifikáció" not in text:
        problems.append(f"the lines were not written into the references section: {text}")
    new = "https://x.atlassian.net/wiki/spaces/D/pages/5/NEW"
    r = alespec(ctx, root, "plugin", "update", "01-docbridge-design-input", "--set", f"conventions:lld={new}",
                "--no-check")
    expect(r, 0, problems=problems, label="update")
    if f"- **LLD (Low Level Design):** {new}" not in conv.read_text(encoding="utf-8"):
        problems.append("update --set conventions:lld did not rewrite the line")
    other = "https://x.atlassian.net/wiki/spaces/D/pages/7/HAND"
    conv.write_text(conv.read_text(encoding="utf-8").replace(new, other), encoding="utf-8")
    r = alespec(ctx, root, "plugin", "conventions")
    expect(r, 1, "--prefer", problems=problems, label="conflict")
    if other not in conv.read_text(encoding="utf-8"):
        problems.append("a conflicting line was rewritten without --prefer")
    r = alespec(ctx, root, "plugin", "conventions", "--prefer", "conventions")
    expect(r, 0, problems=problems, label="prefer conventions")
    own = json.loads((root / ".alespec-plugins/instance/01-docbridge-design-input/to-conventions.json")
                     .read_text(encoding="utf-8"))["lines"]
    if own.get("lld") != [other]:
        problems.append(f"--prefer conventions did not take the line into the instance: {own}")
    r = alespec(ctx, root, "plugin", "unset", "01-docbridge-design-input", "--no-group", "--yes")
    expect(r, 0, problems=problems, label="unset")
    if "- **LLD (Low Level Design):** —" not in conv.read_text(encoding="utf-8"):
        problems.append("unset did not empty the line no other instance gives")
    return done(ctx, problems)


def _setup_engine_instance_lines(ctx):
    """The plugins set up before the project setup (no `conventions.md`): the engine recommends their lines, and
    `render` writes them into the new `conventions.md` — `plugin conventions --check` is then `exit 0`
    (adam-demo: the setup asked the LLD of the docbridge again)."""
    problems = []
    root, err = _with_codes(ctx, ("confluence-docbridge",), sub="proj-lines")
    if err:
        return Result("fail", err)
    r = alespec(ctx, root, "plugin", "setup", "confluence-docbridge", "--answers",
                str(_answers_file(ctx, "dbe", ANSWERS["confluence-docbridge"])), "--yes", "--no-check")
    expect(r, 0, problems=problems, label="setup")
    sheet = {k: v for k, v in SETUP_SHEET.items() if k not in ("ref_lld", "ref_confluence")}
    ans = ctx.workdir / "sheet-lines.json"
    ans.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
    for _ in range(6):
        # the sheet stops at its first missing answer: the sheet again after each one answered here
        alespec(ctx, root, "setup-engine", "answer", "--answers", str(ans))
        r = alespec(ctx, root, "setup-engine", "next", "--json")
        try:
            qid = json.loads(r.stdout).get("id")
        except ValueError:
            break
        if not qid:
            break
        if qid == "ref_lld" and "01-docbridge-design-input" not in json.loads(r.stdout).get("reason", ""):
            problems.append(f"ref_lld is not recommended from the instance: {r.stdout[:200]}")
        alespec(ctx, root, "setup-engine", "answer", qid, "ok")
    alespec(ctx, root, "setup-engine", "answer", "table", "ok")
    r = alespec(ctx, root, "setup-engine", "render")
    expect(r, 0, problems=problems, label="render")
    text = (root / "conventions.md").read_text(encoding="utf-8") if (root / "conventions.md").is_file() else ""
    for want in ("- **LLD (Low Level Design):** https://x.atlassian.net/wiki/spaces/D/pages/1/LLD",
                 "- **Generált dokumentumok a Confluence-ben:** https://x.atlassian.net/wiki/spaces/D/pages/9/Docs"):
        if want not in text:
            problems.append(f"render did not write the instance's line: {want}")
    r = alespec(ctx, root, "plugin", "conventions", "--check")
    expect(r, 0, problems=problems, label="check after render")
    return done(ctx, problems)


def _plugin_manage(ctx):
    """`enable`, `disable`, `rename`, `delete` show in the tree (E4); `delete` does not delete without
    confirmation (`exit 2`), deletes with `--yes`, and prints the orphaned secret names; faulty calls
    end with `exit 2` and the action to take."""
    problems = []
    root, err = _with_codes(ctx, ("jira", "command"))
    if err:
        return Result("fail", err)
    r = alespec(ctx, root, "plugin", "setup", "jira", "--answers",
                str(_answers_file(ctx, "jira", ANSWERS["jira"])), "--yes", "--no-check")
    expect(r, 0, problems=problems, label="setup jira")
    r = alespec(ctx, root, "plugin", "disable", "03-jira-done")
    expect(r, 0, "kikapcsolva", problems=problems, label="disable")
    r = alespec(ctx, root, "plugin", "list")
    if not re.search(r"03-jira-done .*kikapcsolva", r.stdout):
        problems.append("the disabled instance does not show in the tree")
    r = alespec(ctx, root, "plugin", "enable", "03-jira-done")
    expect(r, 0, "bekapcsolva", problems=problems, label="enable")
    r = alespec(ctx, root, "plugin", "rename", "03-jira-done", "jira-close")
    expect(r, 0, "03-jira-close", problems=problems, label="rename")
    r = alespec(ctx, root, "plugin", "rename", "03-jira-close", "05-other")
    expect(r, 2, "sorszám", problems=problems, label="rename with another sequence number")
    r = alespec(ctx, root, "plugin", "list")
    if "03-jira-close" not in r.stdout or "03-jira-done" in r.stdout:
        problems.append("the rename does not show in the tree")
    r = alespec(ctx, root, "plugin", "unset", "03-jira-close")
    expect(r, 2, "--yes", problems=problems, label="delete without confirmation")
    if not (root / ".alespec-plugins" / "instance" / "03-jira-close").is_dir():
        problems.append("`unset` without confirmation took the instance off")
    r = alespec(ctx, root, "plugin", "unset", "03-jira-close", "--yes")
    expect(r, 0, "levéve", problems=problems, label="unset --yes")
    if "Gazdátlan" in r.stdout:
        problems.append("it reported a shared secret name as orphaned")
    alespec(ctx, root, "plugin", "unset", "01-jira-read", "--yes")
    r = alespec(ctx, root, "plugin", "unset", "02-jira-move", "--yes")
    expect(r, 0, "Gazdátlan", "ATLASSIAN_TOKEN", "ATLASSIAN_USER", ".alespec-secrets/local.env",
           problems=problems, label="deleting the last instance")
    r = alespec(ctx, root, "plugin", "setup", "zap", "--yes")
    expect(r, 2, "install-plugin.sh zap --path", problems=problems, label="code not installed")
    r = alespec(ctx, root, "plugin", "setup", "command")
    expect(r, 2, "Megválaszolatlan", "--yes", problems=problems, label="without answers, not in a terminal")
    r = alespec(ctx, root, "plugin", "setup", "command", "--set", "cmdx=1", "--yes")
    expect(r, 2, "Ismeretlen válasz-kulcs: cmdx", problems=problems, label="unknown key")
    r = alespec(ctx, root, "plugin", "setup", "command", "--set", "cmd=true", "--set", "@run=validate_scn", "--yes")
    expect(r, 2, "validate_scan", problems=problems, label="misspelled point")
    if (root / ".alespec-plugins" / "instance").is_dir() and any(p.is_dir() for p in (root / ".alespec-plugins" / "instance").iterdir()):
        problems.append("an instance remained after a faulty call")
    r = alespec(ctx, root, "plugin", "frob")
    expect(r, 2, "./alespec plugin help", problems=problems, label="unknown subcommand")
    r = alespec(ctx, root, "plugin")
    expect(r, 0, "plugin setup", "plugin unset", "install-plugin.sh", problems=problems, label="plugin help")
    return done(ctx, problems)


def _plugin_update_set(ctx):
    """`update <instance> --set k=v --yes` rewrites only key `k`, the other values stay, `check` runs at
    the end (E15); `update` with an answers file leaves the unanswered keys at their existing values."""
    problems = []
    root, err = _with_codes(ctx, ("command", "jira"))
    if err:
        return Result("fail", err)
    r = alespec(ctx, root, "plugin", "setup", "command", "--name", "lint", "--set", "cmd=true",
                "--set", "@run=implement_check", "--set", "where=local", "--yes")
    expect(r, 0, "01-lint: PASS", problems=problems, label="setup + check")
    before = _cfg(root, "01-lint")
    r = alespec(ctx, root, "plugin", "update", "01-lint", "--set", "cmd=true --version", "--yes")
    expect(r, 0, "— check: 01-lint", "01-lint: PASS", problems=problems, label="update --set")
    after = _cfg(root, "01-lint")
    if after["plugin_settings"]["cmd"] != "true --version":
        problems.append(f"`cmd` did not change: {after['plugin_settings']['cmd']!r}")
    rest_b = {k: v for k, v in before["plugin_settings"].items() if k != "cmd"}
    rest_a = {k: v for k, v in after["plugin_settings"].items() if k != "cmd"}
    if rest_a != rest_b or after["run"] != before["run"]:
        problems.append(f"`update --set` rewrote other keys too: {before} → {after}")
    alespec(ctx, root, "plugin", "setup", "jira", "--answers", str(_answers_file(ctx, "jira", ANSWERS["jira"])),
            "--yes", "--no-check")
    path = _answers_file(ctx, "upd", {"transition_map.after_create_pr": "In Review"})
    r = alespec(ctx, root, "plugin", "update", "03-jira-move", "--answers", str(path), "--no-check")
    expect(r, 0, problems=problems, label="update --answers")
    s = _cfg(root, "03-jira-move")["plugin_settings"]
    if s["transition_map"].get("after_create_pr") != "In Review" or s["project_key"] != "DEMO" \
            or s["token_env"] != "ATLASSIAN_TOKEN":
        problems.append(f"`update` with an answers file is wrong: {s}")
    return done(ctx, problems)


# ── the default agent and the model call (`./alespec agent`, `agent_call.py`) ────────────────

PLATFORM_SECTION = {"claude": "claude", "antigravity": "antigravity", "codex": "codex", "copilot": "copilot",
                    "cursor": "cursor"}
PLATFORM_BASE = {"claude": ".claude", "antigravity": ".agents", "codex": ".codex", "copilot": ".github",
                 "cursor": ".cursor"}

STUB = """#!/usr/bin/env python3
import json, os, sys
d = os.environ["STUB_DIR"]
task = os.environ.get("ALESPEC_AGENT_TASK", "")
out = os.environ.get("ALESPEC_AGENT_OUT")
log = os.path.join(d, "calls.log")
with open(log, "a", encoding="utf-8") as f:
    f.write(json.dumps({"bin": os.path.basename(sys.argv[0]), "argv": sys.argv[1:], "task": task}) + "\\n")
plan = json.load(open(os.path.join(d, "plan.json"), encoding="utf-8"))
seq = plan.get(task) or []
n = sum(1 for line in open(log, encoding="utf-8") if json.loads(line)["task"] == task)
if seq and out:
    content = seq[min(n, len(seq)) - 1]
    if content is not None:
        open(out, "w", encoding="utf-8").write(content)
"""


def _stub(ctx, plan, bins=("claude", "codex")):
    """A fake agent instead of the real CLI: returns (env, a function giving the list of calls)."""
    import json
    d = ctx.workdir / "stub"
    d.mkdir(exist_ok=True)
    (d / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
    (d / "calls.log").write_text("", encoding="utf-8")
    for b in bins:
        (d / b).write_text(STUB, encoding="utf-8")
        (d / b).chmod(0o755)
    env = {"STUB_DIR": str(d), "PATH": f"{d}{os.pathsep}{os.environ.get('PATH', '')}", "ALESPEC_NO_MODEL": ""}

    def calls():
        return [json.loads(x) for x in (d / "calls.log").read_text(encoding="utf-8").splitlines() if x.strip()]
    return env, calls


def _registry(root, platform):
    import json
    return json.loads((root / PLATFORM_BASE[platform] / "alespec-install.json").read_text(encoding="utf-8"))


def _ci_agent_registry(ctx):
    """Every platform's install record has `ci_agent` (the value of `<platform>.ci_agent` in `models.json`;
    `@inherit` → `null`), Codex's too; `--default-agent` for a platform that is not installed stops before
    the install, and for an unknown value the wrapper is `exit 2`."""
    import json
    from . import layout
    from .matrix import Combo
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    models = json.loads((ROOT / "prompts" / "models.json").read_text(encoding="utf-8"))
    for plat in ("antigravity", "codex", "copilot", "cursor"):
        r = layout.install(Combo(plat, "hu", "hu"), root)
        if r.returncode != 0:
            problems.append(f"installing {plat} failed: {(r.stdout + r.stderr)[-300:]}")
    for plat in PLATFORM_SECTION:
        want = models[PLATFORM_SECTION[plat]].get("ci_agent") or {}
        model = want.get("model")
        model = None if model in (None, "", "@inherit", "inherit") else model
        got = _registry(root, plat).get("ci_agent")
        if got != {"model": model, "effort": want.get("effort") or None}:
            problems.append(f"{plat}: the install record's `ci_agent` is {got}, expected {{model: {model}, effort: {want.get('effort')}}}")
    r = layout.install(Combo("claude", "hu", "hu"), root, extra_args=("--default-agent", "nincs"))
    if r.returncode != 2 or "Unknown default agent" not in r.stdout + r.stderr:
        problems.append(f"unknown --default-agent: rc={r.returncode} {(r.stdout + r.stderr)[-200:]}")
    other, err = install(ctx, "hu", sub="only-claude")
    if err:
        return Result("fail", err)
    r = layout.install(Combo("claude", "hu", "hu"), other, extra_args=("--default-agent", "codex"))
    if r.returncode == 0 or "is not installed in this project" not in r.stdout + r.stderr:
        problems.append(f"--default-agent not installed: rc={r.returncode} {(r.stdout + r.stderr)[-200:]}")
    return done(ctx, problems)


def _agent_default(ctx):
    """The default agent (E5, E17): with one platform it is the default without a source; the second
    platform with `--default-agent` writes without asking; `./alespec agent show` prints the choice;
    `git check-ignore` measures `.alespec-env/agent.local.env` as ignored; `agent set` switches, and is
    `exit 2` for a platform that is not installed."""
    from . import layout
    from .matrix import Combo
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    r = alespec(ctx, root, "agent", "show")
    expect(r, 0, "Alapértelmezett ágens: claude", "az első telepített platform", "claude-sonnet-5-5",
           problems=problems, label="agent show (one platform)")
    r = layout.install(Combo("cursor", "hu", "hu"), root, extra_args=("--default-agent", "cursor"))
    if r.returncode != 0:
        return Result("fail", f"installing cursor failed: {(r.stdout + r.stderr)[-300:]}")
    env_file = root / ".alespec-env" / "agent.local.env"
    if not env_file.is_file() or "ALESPEC_DEFAULT_AGENT=cursor" not in env_file.read_text(encoding="utf-8"):
        problems.append("--default-agent did not write agent.local.env")
    if git(root, "check-ignore", "-q", ".alespec-env/agent.local.env").returncode != 0:
        problems.append("agent.local.env is not ignored (git check-ignore)")
    if git(root, "check-ignore", "-q", ".alespec-env/README.md").returncode == 0:
        problems.append("the rest of .alespec-env/ was left out of git too")
    r = alespec(ctx, root, "agent", "show")
    expect(r, 0, "Alapértelmezett ágens: cursor", "a te választásod", "További telepített platform: claude",
           problems=problems, label="agent show (choice)")
    r = alespec(ctx, root, "agent", "set", "claude")
    expect(r, 0, "✓ Az alapértelmezett ágens: claude", problems=problems, label="agent set claude")
    r = alespec(ctx, root, "agent")
    expect(r, 0, "Alapértelmezett ágens: claude", problems=problems, label="agent (show)")
    r = alespec(ctx, root, "agent", "set", "codex")
    expect(r, 2, "claude, cursor", problems=problems, label="agent set to a platform not installed")
    return done(ctx, problems)


def _agent_model_calls(ctx):
    """The model call with a fake agent (E6, E16): M8 bad output twice → `instructions.md` from the
    template, with the developer's sentences, `exit 0`; M8 good output → the model's text; M10 bad output
    twice → the questions one by one (`exit 0` with the answers file), good output → the suggested answers
    (one reading `jira` instance); with Codex as the default agent, `codex exec` with the install record's
    `ci_agent` model."""
    import json
    from . import layout
    from .matrix import Combo
    problems = []
    root, err = _with_codes(ctx, ("jira",))
    if err:
        return Result("fail", err)
    sentences = "Nézd meg, hogy a módosított végpontok megfelelnek-e az API-szabványnak."
    base = {"server": "atlassian", "tools": ["getPage"], "@run": "validate_scan", "file:instructions": sentences}
    env, calls = _stub(ctx, {"instructions": ["nem json", "{\"task\": \"\"}"]})
    r = alespec(ctx, root, "plugin", "setup", "mcp", "--answers", str(_answers_file(ctx, "m8a", base)), "--yes",
                "--no-check", env=env)
    expect(r, 0, "a tartalék jön", "a sablonból", problems=problems, label="M8 fallback")
    ins = root / ".alespec-plugins" / "instance" / "01-mcp" / "instructions.md"
    if not ins.is_file() or sentences not in ins.read_text(encoding="utf-8"):
        problems.append("M8 fallback: instructions.md was not made with the developer's sentences")
    if len([c for c in calls() if c["task"] == "instructions"]) != 2:
        problems.append(f"M8: not two attempts: {calls()}")
    env, calls = _stub(ctx, {"instructions": ["{\"task\": \"Check every changed endpoint against the API standard.\"}"]})
    r = alespec(ctx, root, "plugin", "setup", "mcp", "--answers", str(_answers_file(ctx, "m8b", base)), "--yes",
                "--no-check", env=env)
    expect(r, 0, "A modell javaslata", problems=problems, label="M8 good output")
    ins = root / ".alespec-plugins" / "instance" / "02-mcp" / "instructions.md"
    if not ins.is_file() or "Check every changed endpoint" not in ins.read_text(encoding="utf-8"):
        problems.append("M8: instructions.md does not carry the model's text")
    claude_argv = calls()[0]["argv"] if calls() else []
    for needle in ("-p", "--permission-mode", "acceptEdits", "--model", "claude-sonnet-5-5", "--effort", "medium"):
        if needle not in claude_argv:
            problems.append(f"missing from the claude call: {needle} ({claude_argv[1:]})")
    minimal = {"base_url": "https://x.atlassian.net", "project_key": "DEMO", "identifier": "ATLASSIAN"}
    env, calls = _stub(ctx, {"answers": ["{}", "{\"answers\": {\"role\": \"nincs-ilyen\"}}"]})
    r = alespec(ctx, root, "plugin", "setup", "jira", "csak olvassuk a jegyeket", "--answers",
                str(_answers_file(ctx, "m10a", minimal)), "--yes", "--no-check", env=env)
    expect(r, 0, "a kérdések egyenként", problems=problems, label="M10 fallback")
    env, calls = _stub(ctx, {"answers": [json.dumps({"answers": {"role": "source", "base_url": "https://y.atlassian.net",
                                                                  "identifier": "JIRA_Y"}})]})
    r = alespec(ctx, root, "plugin", "setup", "jira", "csak forrásnak kell, a y szerveren", "--yes", "--no-check",
                env=env)
    expect(r, 0, "A modell javaslata", "role = source", problems=problems, label="M10 good output")
    new = sorted(p.name for p in (root / ".alespec-plugins" / "instance").iterdir() if p.is_dir() and "jira" in p.name)[-1:]
    if not new or not new[0].endswith("-jira-read"):
        problems.append(f"M10: the result is not one reading instance: {new}")
    else:
        s = _cfg(root, new[0])["plugin_settings"]
        if s["base_url"] != "https://y.atlassian.net" or s["token_env"] != "JIRA_Y_TOKEN":
            problems.append(f"M10: the suggested answers did not get into the config: {s}")
    r = layout.install(Combo("codex", "hu", "hu"), root, extra_args=("--default-agent", "codex"))
    if r.returncode != 0:
        return Result("fail", f"installing codex failed: {(r.stdout + r.stderr)[-300:]}")
    env, calls = _stub(ctx, {"instructions": ["{\"task\": \"Check the endpoints.\"}"]})
    r = alespec(ctx, root, "plugin", "setup", "mcp", "--answers", str(_answers_file(ctx, "m8c", base)), "--yes",
                "--no-check", env=env)
    expect(r, 0, problems=problems, label="M8 with Codex")
    got = [c for c in calls() if c["bin"] == "codex"]
    argv = got[0]["argv"] if got else []
    models = json.loads((ROOT / "prompts" / "models.json").read_text(encoding="utf-8"))["codex"]["ci_agent"]
    for needle in ("exec", "--sandbox", "workspace-write", "--skip-git-repo-check", "-C", "-m", models["model"],
                   f'model_reasoning_effort="{models["effort"]}"'):
        if needle not in argv:
            problems.append(f"missing from the codex exec call: {needle} ({argv[:-1]})")
    # M9 with Codex: its background session does not see the project's MCP servers (measured) → no
    # tool-list call to Codex (it says why); the plugin is shared, so the other agent (claude) is still asked
    env, calls = _stub(ctx, {"tools": ["{\"server_visible\": true, \"tools\": [\"getPage\"]}"],
                             "instructions": ["{\"task\": \"Check the endpoints.\"}"]})
    no_tools = {k: v for k, v in base.items() if k != "tools"}
    r = alespec(ctx, root, "plugin", "setup", "mcp", "--answers", str(_answers_file(ctx, "m9c", no_tools)), "--yes",
                "--no-check", env=env)
    if "nem látja a projekt MCP-szervereit" not in r.stdout + r.stderr:
        problems.append(f"M9 with Codex: no reason for the manual list: {(r.stdout + r.stderr)[-400:]}")
    if [c for c in calls() if c["task"] == "tools" and c["bin"] == "codex"]:
        problems.append("M9 with Codex: there was a tool-list call to Codex after all")
    return done(ctx, problems)


def _agent_m9_tty(ctx):
    """M9 in a terminal, with a fake agent (E16): bad output twice → the manual list (the question),
    `exit 0`; good output → the model's list is the default (Enter accepts it)."""
    import pty
    import select
    import time
    problems = []
    root, err = _with_codes(ctx, ("knowledge-base",))
    if err:
        return Result("fail", err)

    def run_pty(env, keys):
        full = dict(os.environ, **GIT_ENV, **env)
        full.pop("ALESPEC_PROJECT", None)
        pid, fd = pty.fork()
        if pid == 0:
            os.chdir(root)
            os.execvpe(str(root / "alespec"), [str(root / "alespec"), "plugin", "setup", "knowledge-base",
                                                "--set", "server=atlassian", "--set", "@run=spec_sources",
                                                "--no-check"], full)
        out = b""
        end = time.time() + 60
        sent = 0
        while time.time() < end:
            r, _, _ = select.select([fd], [], [], 0.3)
            if r:
                try:
                    chunk = os.read(fd, 4096)
                except OSError:
                    break
                if not chunk:
                    break
                out += chunk
            elif sent < len(keys) and b"> " in out[-200:]:
                os.write(fd, keys[sent])
                sent += 1
        _p, status = os.waitpid(pid, 0)
        return os.waitstatus_to_exitcode(status), out.decode("utf-8", "replace")

    env, calls = _stub(ctx, {"tools": ["x", "{\"server_visible\": false, \"tools\": []}"]})
    rc, out = run_pty(env, [b"searchConfluence\n"] + [b"\n"] * 12)
    if rc != 0 or "kézzel add meg" not in out:
        problems.append(f"M9 fallback: rc={rc} {out[-600:]}")
    elif _cfg(root, "01-knowledge-base")["plugin_settings"]["tools"] != ["searchConfluence"]:
        problems.append("M9 fallback: the manual list did not get into the config")
    env, calls = _stub(ctx, {"tools": ["{\"server_visible\": true, \"tools\": [\"mcp__atlassian__search\", \"getPage\"]}"]})
    rc, out = run_pty(env, [b"\n"] * 12)
    if rc != 0:
        problems.append(f"M9 good output: rc={rc} {out[-600:]}")
    elif _cfg(root, "02-knowledge-base")["plugin_settings"]["tools"] != ["search", "getPage"]:
        problems.append(f"M9: the model's list did not become the default: {_cfg(root, '02-knowledge-base')['plugin_settings']['tools']}")
    return done(ctx, problems)



def _doctor_secrets(ctx):
    """`./alespec doctor` (E8): `exit 0` on a fresh install (there may be warnings); with an old format
    marker and a platform's missing install record it prints the error and the fix command, `exit 1`.
    `./alespec secrets`: the names, where the value comes from, whether CI needs it — never the value;
    an empty slot is `exit 1`."""
    import json
    from . import layout
    from .matrix import Combo
    from .t0scripts import conventions
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    r = alespec(ctx, root, "doctor")
    expect(r, 0, "Python", "claude: telepítve", "nincs conventions.md", "Ép", problems=problems, label="fresh")
    (root / "conventions.md").write_text(conventions().replace("**Konvenciók formátuma:** 10",
                                                               "**Konvenciók formátuma:** 5"), encoding="utf-8")
    r = alespec(ctx, root, "doctor")
    expect(r, 1, "a conventions.md formátuma régi: 5", "/as-project-setup frissítés", problems=problems,
           label="old marker")
    (root / "conventions.md").write_text(conventions(), encoding="utf-8")
    res = layout.install(Combo("copilot", "hu", "hu"), root)
    if res.returncode != 0:
        return Result("fail", f"installing copilot failed: {(res.stdout + res.stderr)[-300:]}")
    (root / ".github" / "alespec-install.json").unlink()
    r = alespec(ctx, root, "doctor")
    expect(r, 1, "copilot: a keret scriptjei megvannak, de a nyilvántartás (.github/alespec-install.json) hiányzik",
           "./install.sh --platform copilot", problems=problems, label="missing install record")
    inst = root / ".alespec-plugins" / "instance" / "07-jira-x"
    inst.mkdir(parents=True, exist_ok=True)
    (inst / "config.json").write_text(json.dumps({"plugin": "jira", "enabled": True, "plugin_settings": {
        "token_env": "JIRA_X_TOKEN", "email_env": "JIRA_X_EMAIL"}}), encoding="utf-8")
    sec = root / ".alespec-secrets"
    sec.mkdir(exist_ok=True)
    (sec / "local.env").write_text("JIRA_X_TOKEN=titkos-ertek-42\nJIRA_X_EMAIL=\n", encoding="utf-8")
    r = alespec(ctx, root, "secrets")
    expect(r, 1, "JIRA_X_TOKEN", "beállítva: .alespec-secrets/local.env", "JIRA_X_EMAIL",
           "ÜRES: .alespec-secrets/local.env", "CI-ben is kell", "07-jira-x", problems=problems, label="secrets")
    if "titkos-ertek-42" in r.stdout + r.stderr:
        problems.append("secrets printed a secret's value")
    (sec / "local.env").write_text("JIRA_X_TOKEN=titkos-ertek-42\nJIRA_X_EMAIL=a@b.c\n", encoding="utf-8")
    r = alespec(ctx, root, "secrets")
    expect(r, 0, "Minden szükséges titok be van állítva", problems=problems, label="secrets, all set")
    return done(ctx, problems)


def _test_latest(ctx):
    """`./alespec test unit` (E7): the run's dir is `test-runs/unit/<UTC>/local/` with `results.json`;
    `test-runs/latest.json` is a file (not a link), its `unit` key is the run's, the other categories'
    keys stay; without a category, the usage and the categories, `exit 2`."""
    import json
    import re as _re
    from .t0scripts import DT_HEAD, conventions
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    row = "| unit | gyors | — | `python3 -c pass` | — | — | — | lokális | validate |\n"
    (root / "conventions.md").write_text(
        conventions().replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD + row
                              + "\n"), encoding="utf-8")
    (root / "test-runs").mkdir()
    old = {"e2e": {"path": "test-runs/e2e/2026-01-01T00-00Z/remote", "env": "remote",
                   "finished_at": "2026-01-01T00-00Z", "verdict": "FAIL", "passed": 1, "failed": 1, "skipped": 0}}
    (root / "test-runs" / "latest.json").write_text(json.dumps(old), encoding="utf-8")
    r = alespec(ctx, root, "test")
    expect(r, 2, "./alespec test <kategória>", "unit", problems=problems, label="without category")
    r = alespec(ctx, root, "test", "unit")
    expect(r, 0, "VERDICT: PASS", problems=problems, label="test unit")
    runs = sorted((root / "test-runs" / "unit").glob("*/local/results.json"))
    if len(runs) != 1 or not _re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d-\d\dZ", runs[0].parent.parent.name):
        problems.append(f"the run's dir is not test-runs/unit/<UTC>/local/: {runs}")
    latest = root / "test-runs" / "latest.json"
    if latest.is_symlink() or not latest.is_file():
        problems.append("latest.json is not a file")
    else:
        data = json.loads(latest.read_text(encoding="utf-8"))
        u = data.get("unit") or {}
        if u.get("verdict") != "PASS" or u.get("env") != "local" or not runs \
                or u.get("path") != runs[0].parent.relative_to(root).as_posix():
            problems.append(f"the unit key of latest.json is not the run's: {u}")
        if data.get("e2e") != old["e2e"]:
            problems.append("another category's key in latest.json changed")
    r = alespec(ctx, root, "test", "unit", "staging")
    expect(r, 2, problems=problems, label="unknown environment")
    return done(ctx, problems)


SETUP_SHEET = {
    "vcs": "git", "main_branch": "ok", "branch_naming": "ok", "provider": "local", "repo_url": "ok",
    "merge_type": "ok", "overview": "Egy kis demó szolgáltatás.", "language": "Python", "runtime": "CPython 3.12",
    "framework": "—", "package_manager": "pip", "build_tool": "—", "containerization": "ok",
    "test_framework": "pytest", "test_categories": "unit", "run_command.unit": "python3 -c pass",
    "run_env.unit": "ok", "run_workdir.unit": "ok", "test_glob.unit": "tests/**/test_*.py", "implement_checks": "none",
    "architecture": "none — egyetlen modul", "ref_lld": "docs/lld.md", "ref_hld": "ok", "ref_api": "ok",
    "ref_api_guideline": "ok", "ref_db": "ok", "ref_external": "ok", "ref_kb": "ok", "ref_confluence": "ok",
    "test_conventions": "not-yet — a csapat később adja meg", "report": "undecided", "pr_submission": "ok",
    "skip_pr_validation": "ok", "deploy_state": "ok", "cycle_dev_test": "ok", "trial_state": "ok", "https": "ok", "local_tls": "ok",
    "issue_target": "undecided", "version": "ok", "version_sync": "ok", "gitignore_test_runs": "ok",
    "deploy_conditions": "ok", "dev_deploy_validate": "ok", "support_code": "ok"}


def _setup_engine(ctx):
    """`./alespec setup-engine` (E9): driven through with the answer sheet on an empty project, it renders a
    `conventions.md` for which `conventions-check.py values` and `run-tests.py --deploy-state
    --allow-undecided` are `exit 0`; after a half-done sheet the full sheet continues from there (it does not
    ask again); `finish` commits on the setup branch and deletes the state files; the core cannot be
    `undecided`; section mode gives only the section's questions; `frissítés` migrates the old format with
    `conventions-check.py upgrade`."""
    import json
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    scripts = root / ".claude" / "scripts"
    if not (scripts / "conventions-template.md").is_file():
        problems.append("the installer did not write conventions-template.md")
    sheet = ctx.workdir / "sheet.json"
    half = ctx.workdir / "half.json"
    sheet.write_text(json.dumps(SETUP_SHEET, ensure_ascii=False), encoding="utf-8")
    half.write_text(json.dumps(dict(list(SETUP_SHEET.items())[:10]), ensure_ascii=False), encoding="utf-8")
    r = alespec(ctx, root, "setup-engine", "next")
    expect(r, 0, "[vcs]", "Ajánlás: git", problems=problems, label="next")
    # one round (live Copilot trial: 32 questions one by one): at most five questions, the later ones from the
    # recommendations; the state does not change
    r = alespec(ctx, root, "setup-engine", "next", "--json", "--round")
    try:
        views = json.loads(r.stdout)["round"]
        ids = [v["id"] for v in views]
        if len(ids) != 5 or ids[0] != "vcs" or "main_branch" not in ids:
            problems.append(f"the round is not the first five questions: {ids}")
        # the framework's fixed default is not "detected from the repo" (live trial: `0.1.0`, `squash`)
        why = {v["id"]: v["reason"] for v in views}
        if why.get("merge_type") != "a keret alapértéke" or why.get("vcs") != "a repóból felismerve":
            problems.append(f"the recommendation's reason is wrong: {why}")
    except (ValueError, KeyError):
        problems.append(f"the round output is not JSON: {r.stdout[:160]}")
    state = json.loads((root / ".alespec-requests" / "setup-state.json").read_text(encoding="utf-8"))
    if state["answers"]:
        problems.append(f"the round left an answered question in the state: {list(state['answers'])}")
    r = alespec(ctx, root, "setup-engine", "answer", "architecture", "undecided")
    expect(r, 2, "most kell dönteni", problems=problems, label="the core is not undecided")
    # the model's proposals file (M1–M7): a valid entry is a recommendation, one outside the schema is dropped
    (root / ".alespec-requests" / "setup-proposals.json").write_text(json.dumps({
        "architecture": {"value": "api: végpontok -> service; service: üzleti logika -> —", "reason": "a kódból"},
        "overview": "nem objektum"}, ensure_ascii=False), encoding="utf-8")
    r = alespec(ctx, root, "setup-engine", "next")
    expect(r, 0, "„overview” bejegyzése nem a séma szerinti", problems=problems, label="proposal schema")
    r = alespec(ctx, root, "setup-engine", "answer", "architecture", "ok")
    expect(r, 0, "service", problems=problems, label="proposal accepted")
    alespec(ctx, root, "setup-engine", "reset")
    r = alespec(ctx, root, "setup-engine", "answer", "--answers", str(half))
    expect(r, 1, "nincs válasz a lapon", problems=problems, label="half-done sheet")
    state = json.loads((root / ".alespec-requests" / "setup-state.json").read_text(encoding="utf-8"))
    first = dict(state["answers"])
    r = alespec(ctx, root, "setup-engine", "answer", "--answers", str(sheet))
    expect(r, 0, "minden kérdés megválaszolva", problems=problems, label="full sheet")
    state = json.loads((root / ".alespec-requests" / "setup-state.json").read_text(encoding="utf-8"))
    if any(state["answers"].get(k) != v for k, v in first.items()):
        problems.append("continuing overwrote the earlier answers")
    r = alespec(ctx, root, "setup-engine", "table")
    expect(r, 0, "| T06 |", "NEM ALKALMAZVA", problems=problems, label="table")
    if re.search(r'\{"|\[\]|\[\{', r.stdout or ""):
        problems.append("the table shows raw JSON (live trial: the report, the version sync, the lists)")
    pending = root / ".alespec-requests" / "conventions-pending.md"
    if "**Dátum:**" not in (pending.read_text(encoding="utf-8") if pending.is_file() else ""):
        problems.append("conventions-pending.md was not made with the Dátum line")
    r = alespec(ctx, root, "setup-engine", "render")
    expect(r, 0, "conventions.md", problems=problems, label="render")
    conv = (root / "conventions.md").read_text(encoding="utf-8") if (root / "conventions.md").is_file() else ""
    for needle in ("Egy kis demó szolgáltatás.", "**LLD (Low Level Design):** docs/lld.md",
                   "**Deploy állapota:** `not-needed — ", "**Ciklusvégi dev-teszt:** nem", "| unit | gyors | — | `python3 -c pass` |",
                   "nincs előírás — egyetlen modul"):
        if needle not in conv:
            problems.append(f"missing from the rendered conventions.md: {needle}")
    for args, label in ((["conventions-check.py", "values"], "values"),
                        (["run-tests.py", "--deploy-state", "--allow-undecided"], "deploy-state")):
        r = ctx.run(["python3", str(scripts / args[0]), *args[1:]], cwd=root)
        expect(r, 0, problems=problems, label=label)
    r = alespec(ctx, root, "setup-engine", "check")
    expect(r, 0, "A minőségi ellenőrzés zöld", problems=problems, label="check")
    r = alespec(ctx, root, "setup-engine", "finish")
    expect(r, 0, "Commitolva", problems=problems, label="finish")
    if "/as-project-setup deploy" in r.stdout:
        problems.append("finish reports an open deploy state, although the default is `not-needed` (L37-D23)")
    if "as-write-code-plan megáll" not in r.stdout:
        problems.append("finish does not say that the code plan stops on the undecided test report (adam-demo)")
    branch = git(root, "branch", "--show-current").stdout.strip()
    if branch != "feature/project-setup":
        problems.append(f"finish did not commit on the setup branch: {branch}")
    left = [n for n in ("setup-state.json", "setup-proposals.json", "conventions-pending.md")
            if (root / ".alespec-requests" / n).exists()]
    if left:
        problems.append(f"left after finish: {left}")
    # the T02 recommendation comes from the categories' report files (adam-demo: `undecided` was recommended,
    # and the first cycle's code plan stopped on it); without a report file it stays `undecided`, with the warning
    root2, err = install(ctx, "hu", sub="proj-report")
    if err:
        problems.append(err)
    else:
        for cmd, want in (("ok", "pytest | python3 -m pytest --junitxml=junit.xml | junit.xml"),
                          ("python3 -c pass", "undecided")):
            alespec(ctx, root2, "setup-engine", "reset")
            part = {k: v for k, v in SETUP_SHEET.items() if k != "report"}
            part["run_command.unit"] = cmd
            ans = ctx.workdir / "sheet-report.json"
            ans.write_text(json.dumps(part, ensure_ascii=False), encoding="utf-8")
            alespec(ctx, root2, "setup-engine", "answer", "--answers", str(ans))
            r = alespec(ctx, root2, "setup-engine", "next", "--json")
            try:
                v = json.loads(r.stdout)
                if v.get("id") != "report" or want not in str(v.get("recommendation")):
                    problems.append(f"T02 with `{cmd}`: {v.get('id')} → {v.get('recommendation')!r}")
                if want == "undecided" and "as-write-code-plan" not in str(v.get("reason")):
                    problems.append(f"the undecided T02 does not warn about the code plan: {v.get('reason')!r}")
            except ValueError:
                problems.append(f"T02 next is not JSON: {r.stdout[:160]}")
        # section mode (`/as-project-setup test-report`): the categories are not answers there, the rows come
        # from the `## Teszt-futtatás` table of the existing conventions.md
        alespec(ctx, root2, "setup-engine", "reset")
        full = dict(SETUP_SHEET, **{"run_command.unit": "ok"})
        ans.write_text(json.dumps(full, ensure_ascii=False), encoding="utf-8")
        alespec(ctx, root2, "setup-engine", "answer", "--answers", str(ans))
        alespec(ctx, root2, "setup-engine", "render")
        alespec(ctx, root2, "setup-engine", "finish")
        r = alespec(ctx, root2, "setup-engine", "next", "--section", "test-report", "--json")
        try:
            v = json.loads(r.stdout)
            if v.get("id") != "report" or "python3 -m pytest --junitxml=junit.xml | junit.xml" not in str(
                    v.get("recommendation")):
                problems.append(f"section-mode T02: {v.get('id')} → {v.get('recommendation')!r}")
        except ValueError:
            problems.append(f"section-mode T02 next is not JSON: {r.stdout[:160]}")
    # section mode: only the section's questions
    r = alespec(ctx, root, "setup-engine", "next", "--section", "deploy", "--json")
    expect(r, 0, problems=problems, label="section")
    try:
        if json.loads(r.stdout)["id"] != "deploy_state":
            problems.append(f"the deploy section's first question is not deploy_state: {r.stdout[:120]}")
    except (ValueError, KeyError):
        problems.append(f"the section-mode output is not JSON: {r.stdout[:120]}")
    for qid, val in (("deploy_state", "not-needed — nincs telepítés"), ("trial_state", "not-needed — nincs"),
                     ("cycle_dev_test", "nem"), ("deploy_conditions", "none"),
                     ("dev_deploy_validate", "no — nincs dev-környezet")):
        alespec(ctx, root, "setup-engine", "answer", qid, val)
    r = alespec(ctx, root, "setup-engine", "next")
    expect(r, 0, "Minden kérdés megválaszolva", problems=problems, label="end of section")
    r = alespec(ctx, root, "setup-engine", "render")
    conv = (root / "conventions.md").read_text(encoding="utf-8")
    if "**Deploy állapota:** `not-needed — nincs telepítés`" not in conv or "Egy kis demó" not in conv:
        problems.append("section mode did not rewrite the existing conventions.md")
    # section mode commits too (`vcs` is not a question here: the repository decides), and only then deletes the state
    r = alespec(ctx, root, "setup-engine", "finish")
    expect(r, 0, "Commitolva", problems=problems, label="section finish")
    if git(root, "log", "-1", "--format=%s").stdout.strip() != "chore: project setup — deploy":
        problems.append("section mode's finish did not commit (or not with the section's message)")
    # the update: old format marker → upgrade; the format-`9` shape: `undecided` trial state, without the dev-test field
    # (improve-list37 `L37-D28`: the four rows rewritable one by one, the current value is the recommendation)
    if "**Ciklusvégi dev-teszt:** nem" not in conv:
        problems.append("section mode did not write the `Ciklusvégi dev-teszt` field")
    old = re.sub(r"\*\*Ciklusvégi dev-teszt:\*\*[^\n]*\n", "", conv)
    old = re.sub(r"(\*\*Próba-telepítés állapota:\*\*) `[^`]*`", r"\1 `undecided`", old)
    (root / "conventions.md").write_text(old.replace("**Konvenciók formátuma:** 10", "**Konvenciók formátuma:** 9"),
                                         encoding="utf-8")
    git(root, "commit", "-q", "-am", "régi formátum")
    r = alespec(ctx, root, "setup-engine", "next", "--update")
    expect(r, 0, "[deploy_state]", problems=problems, label="update")
    expect(r, 0, "a mostani érték: not-needed — nincs telepítés", problems=problems, label="update recommendation")
    r = alespec(ctx, root, "setup-engine", "table")
    for want in ("Ciklusvégi dev-teszt: nem", "Próba-telepítés", "HTTPS"):
        if want not in r.stdout:
            problems.append(f"missing from the update table: {want!r}")
    for qid in ("deploy_state", "cycle_dev_test", "trial_state", "https"):
        alespec(ctx, root, "setup-engine", "answer", qid, "ok")
    r = alespec(ctx, root, "setup-engine", "answer", "upgrade", "yes")
    r = alespec(ctx, root, "setup-engine", "render")
    expect(r, 0, "upgrade --apply", problems=problems, label="update render")
    upd = (root / "conventions.md").read_text(encoding="utf-8")
    if "**Konvenciók formátuma:** 10" not in upd:
        problems.append("the update did not move the marker to the current format")
    for want in ("**Ciklusvégi dev-teszt:** nem", "**Próba-telepítés állapota:** `not-needed — a ciklus nem próbálja ki",
                 "**HTTPS mindenhol:** nem — helyi fejlesztésnél a http elfogadott",
                 "**Deploy állapota:** `not-needed — nincs telepítés`"):
        if upd.count(want) != 1:
            problems.append(f"not present exactly once after the update: {want!r}")
    r = alespec(ctx, root, "setup-engine", "finish")
    expect(r, 0, "Commitolva", problems=problems, label="update finish")
    if git(root, "log", "-1", "--format=%s").stdout.strip() != "chore: project setup — update":
        problems.append("the update's finish did not commit (live trial: the state was deleted, the commit was skipped)")
    if git(root, "status", "--porcelain", "--", "conventions.md").stdout.strip():
        problems.append("conventions.md remained uncommitted after the update")
    return done(ctx, problems)


def _schema_q(code, qid):
    """A question of a factory plugin's own `setup.json` (its `normalize` / `detect` rule is the plugin's)."""
    import json
    data = json.loads((ROOT / "prompts" / "plugins" / code / "setup.json").read_text(encoding="utf-8"))
    return next(q for q in data["questions"] if q["id"] == qid)


def _plugin_jira_root(ctx):
    """The `jira` address from any Jira page (board, backlog) is cut to the root, and the CLI prints what it
    became — live trial: the user gave the backlog address, the plugin would have appended `/rest/api/…` to it."""
    problems = []
    root, err = _with_codes(ctx, ("jira",))
    if err:
        return Result("fail", err)
    board = "https://x.atlassian.net/jira/software/projects/SCRUM/boards/1/backlog"
    ans = {"identifier": "ATLASSIAN", "role": "follow", "base_url": board, "deployment": "cloud",
           "project_key": "SCRUM"}
    r = alespec(ctx, root, "plugin", "setup", "jira", "--answers", str(_answers_file(ctx, "jr", ans)), "--yes",
                "--no-check")
    expect(r, 0, "https://x.atlassian.net", problems=problems, label="setup jira")
    import json
    for cfg in sorted((root / ".alespec-plugins" / "instance").glob("*-jira-*/config.json")):
        got = json.loads(cfg.read_text(encoding="utf-8")).get("plugin_settings", {}).get("base_url")
        if got != "https://x.atlassian.net":
            problems.append(f"{cfg.parent.name}: base_url is not the root: {got!r}")
    import importlib
    import sys
    sys.path.insert(0, str(ROOT / "prompts" / "scripts"))
    cli = importlib.import_module("alespec_plugin_cli")
    for given, want in (("https://jira.corp.example/jira/secure/RapidBoard.jspa?rapidView=1",
                         "https://jira.corp.example/jira"),
                        ("https://jira.corp.example/browse/ABC-12", "https://jira.corp.example"),
                        ("https://x.atlassian.net", "https://x.atlassian.net")):
        got = cli.normalize(_schema_q("jira", "base_url"), given)[0]
        if got != want:
            problems.append(f"jira base_url normalize({given!r}) = {got!r}, not {want!r}")
    return done(ctx, problems)


def _pty_run(root, args, rules, env=None, limit=90):
    """One `./alespec` run in a terminal (pty): for every question (the output ends in `>`, `:`, `]` or `)`) the
    answer of the first not-yet-used pattern found in the text before the question, otherwise Enter.
    → (exit code, output)."""
    import pty
    import select
    import signal
    import time
    full = dict(os.environ, **GIT_ENV)
    full["ALESPEC_NO_MODEL"] = "1"
    full["ALESPEC_NO_URL_PROBE"] = "1"
    full.update(env or {})
    full.pop("ALESPEC_PROJECT", None)
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(str(root))
        os.execve(str(Path(root) / "alespec"), ["alespec", *args], full)
    pending, out, used = "", "", []
    deadline = time.time() + limit
    while time.time() < deadline:
        ready, _, _ = select.select([fd], [], [], 0.4)
        if ready:
            try:
                data = os.read(fd, 4096).decode("utf-8", "replace")
            except OSError:
                break
            if not data:
                break
            pending += data
            out += data
            continue
        if pending and pending.rstrip(" ").endswith((">", ":", "]", ")")):
            answer = ""
            for k, v in rules.items():
                if k in pending and k not in used:
                    answer = v
                    used.append(k)
                    break
            os.write(fd, (answer + "\r").encode())
            pending = ""
    else:
        os.kill(pid, signal.SIGKILL)
        out += "\n== TIMEOUT"
    _, status = os.waitpid(pid, 0)
    return os.waitstatus_to_exitcode(status), out


def _plugin_detect_fallback(ctx):
    """A `detect` list with a built-in fact at its end (`sonar-remote` `project_key`): without
    `sonar-project.properties` the project folder's name is the value, with it the file's key."""
    problems = []
    for sub, props, want in (("detect-fb", None, None), ("detect-props", "sonar.projectKey=props-key\n", "props-key")):
        root, err = _with_codes(ctx, ("sonar-remote",), sub=sub)
        if err:
            return Result("fail", err)
        if props:
            (root / "sonar-project.properties").write_text(props, encoding="utf-8")
        ans = {"identifier": "SQ", "host": "sonar.corp.example"}
        r = alespec(ctx, root, "plugin", "setup", "sonar-remote", "--answers",
                    str(_answers_file(ctx, f"fb-{sub}", ans)), "--yes", "--no-check",
                    env={"ALESPEC_NO_URL_PROBE": "1"})   # the fake host is never probed: DNS may hang for minutes
        expect(r, 0, problems=problems, label=f"setup ({sub})")
        name = next((d.name for d in sorted((root / ".alespec-plugins" / "instance").glob("*-sonar-remote"))), None)
        got = _cfg(root, name).get("plugin_settings", {}).get("project_key") if name else None
        if got != (want or root.name):
            problems.append(f"{sub}: project_key {got!r}, expected {(want or root.name)!r}")
    return done(ctx, problems)


def _plugin_locate_prefix(ctx):
    """The `locate` rule of a `normalize` (`sonar-remote` host): a Sonar server answering only under `/sonar` —
    from the address without a path, and from a bare host, the setup writes `path_prefix: /sonar` (and the scheme
    that answered); with probing off (`ALESPEC_NO_URL_PROBE=1`) nothing is probed, the prefix stays empty."""
    import http.server
    import threading

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            ok = self.path == "/sonar/api/system/status"
            self.send_response(200 if ok else 404)
            self.end_headers()
            self.wfile.write(b'{"status":"UP"}' if ok else b"404 page not found")

        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    problems = []
    try:
        cases = (("loc-url", f"http://127.0.0.1:{port}/", {}, "/sonar"),
                 ("loc-host", f"127.0.0.1:{port}", {}, "/sonar"),
                 ("loc-off", f"http://127.0.0.1:{port}/", {"ALESPEC_NO_URL_PROBE": "1"}, ""))
        for sub, host, env, want in cases:
            root, err = _with_codes(ctx, ("sonar-remote",), sub=sub)
            if err:
                return Result("fail", err)
            ans = {"identifier": "SQ", "host": host, "project_key": "acme"}
            r = alespec(ctx, root, "plugin", "setup", "sonar-remote", "--answers",
                        str(_answers_file(ctx, f"loc-{sub}", ans)), "--yes", "--no-check", env=env)
            expect(r, 0, problems=problems, label=f"setup ({sub})")
            name = next((d.name for d in sorted((root / ".alespec-plugins" / "instance").glob("*-sonar-remote"))),
                        None)
            st = _cfg(root, name).get("plugin_settings", {}) if name else {}
            if st.get("path_prefix") != want or (want and st.get("scheme") != "http"):
                problems.append(f"{sub}: path_prefix {st.get('path_prefix')!r}, scheme {st.get('scheme')!r} "
                                f"(expected {want!r}, http)")
    finally:
        srv.shutdown()
    return done(ctx, problems)


def _plugin_url_normalize(ctx):
    """improve-list36 — the address of any page of a service is fine: from the `testmo` address the root and
    the project ID (`site-root`); from an address pasted into the `sonar-remote` host the host, the scheme,
    the port, the path prefix and the project key (`url-host`) — a key given in an answers file (here the
    scheme's) wins over the address if the question comes later; from the `jira` address the project key
    too; a Confluence page address without the editor path and the parameters, and a short link is a wrong
    answer (`confluence-page`)."""
    problems = []
    root, err = _with_codes(ctx, ("testmo", "sonar-remote", "jira", "confluence-docbridge"))
    if err:
        return Result("fail", err)
    # the error for an address failing `require` is the plugin's own language text (`invalid_url`), not the framework's
    ans = {"use": "design-input", "identifier": "CONF", "conventions:lld": "https://x.atlassian.net/wiki/x/AbCd"}
    r = alespec(ctx, root, "plugin", "setup", "confluence-docbridge", "--answers", str(_answers_file(ctx, "cf", ans)),
                "--yes", "--no-check")
    expect(r, 2, "/wiki/spaces/<KULCS>/pages/<szám>/", problems=problems, label="confluence short link")
    ans = {"identifier": "QA", "use": "both", "instance": "https://acme.testmo.net/projects/view/7"}
    r = alespec(ctx, root, "plugin", "setup", "testmo", "--answers", str(_answers_file(ctx, "tm", ans)), "--yes",
                "--no-check")
    expect(r, 0, "https://acme.testmo.net", "project_id=7", problems=problems, label="setup testmo")
    for cfg in sorted((root / ".alespec-plugins" / "instance").glob("*-testmo-*/config.json")):
        import json
        s = json.loads(cfg.read_text(encoding="utf-8")).get("plugin_settings", {})
        if (s.get("instance"), str(s.get("project_id"))) != ("https://acme.testmo.net", "7"):
            problems.append(f"{cfg.parent.name}: {s.get('instance')!r}, {s.get('project_id')!r}")
    ans = {"identifier": "SQ", "host": "http://sonar.corp.example:9000/sonar/dashboard?id=shop-api"}
    r = alespec(ctx, root, "plugin", "setup", "sonar-remote", "--answers", str(_answers_file(ctx, "sq", ans)),
                "--yes", "--no-check")
    expect(r, 0, "sonar.corp.example", "port=9000", "path_prefix=/sonar", problems=problems, label="setup sonar")
    name = next((p.name for p in sorted((root / ".alespec-plugins" / "instance").glob("*-sonar-remote"))), None)
    s = _cfg(root, name).get("plugin_settings", {}) if name else {}
    want = {"scheme": "http", "host": "sonar.corp.example", "port": "9000", "path_prefix": "/sonar",
            "project_key": "shop-api"}
    got = {k: s.get(k) for k in want}
    if got != want:
        problems.append(f"sonar-remote: {got} (expected {want})")
    import importlib
    import importlib.util
    import json
    import sys
    sys.path.insert(0, str(ROOT / "prompts" / "scripts"))
    cli = importlib.import_module("alespec_plugin_cli")
    q = _schema_q("jira", "base_url")
    if cli.normalize(q, "https://x.atlassian.net/browse/SHOP-12") != ("https://x.atlassian.net", {"project_key": "SHOP"}):
        problems.append(f"jira: {cli.normalize(q, 'https://x.atlassian.net/browse/SHOP-12')}")
    q = _schema_q("confluence-docbridge", "conventions:lld")
    got = cli.parse_value(q, "https://x.atlassian.net/wiki/spaces/D/pages/edit-v2/12?draftShareId=1, "
                             "https://x.atlassian.net/wiki/spaces/D/pages/34/LLD?atlOrigin=a")
    if got != ["https://x.atlassian.net/wiki/spaces/D/pages/12", "https://x.atlassian.net/wiki/spaces/D/pages/34/LLD"]:
        problems.append(f"confluence-page: {got}")
    # several addresses: in one line with spaces or with line breaks; in a terminal one more per line after the first (empty: done)
    got = cli.parse_value(q, "https://x.atlassian.net/wiki/spaces/D/pages/1/A https://x.atlassian.net/wiki/spaces/D/pages/2/B\n"
                             "https://x.atlassian.net/wiki/spaces/D/pages/3/C")
    if len(got) != 3:
        problems.append(f"the addresses separated by spaces / line breaks: {got}")
    # in a terminal the address list (`"type": "list", "item": "url"` — in any plugin's schema): one per line,
    # numbered; every address probed right away; an empty line: done; an empty first line keeps the current one
    import builtins
    os.environ["ALESPEC_NO_URL_PROBE"] = "1"
    feed = iter(["https://x.atlassian.net/wiki/spaces/D/pages/1/A", "nem-cím",
                 "https://x.atlassian.net/wiki/spaces/D/pages/7/B?atlOrigin=x https://x.atlassian.net/wiki/spaces/D/pages/1/A",
                 "https://x.atlassian.net/wiki/spaces/D/pages/8/C", "", ""])
    real_input = builtins.input
    builtins.input = lambda prompt="": next(feed)
    try:
        asker = object.__new__(cli.Asker)
        got = asker._ask_url_list(q, [])
        kept = asker._ask_url_list(q, ["https://x.atlassian.net/wiki/spaces/D/pages/9/OLD"])
    finally:
        builtins.input = real_input
        os.environ.pop("ALESPEC_NO_URL_PROBE", None)
    if got != ["https://x.atlassian.net/wiki/spaces/D/pages/1/A", "https://x.atlassian.net/wiki/spaces/D/pages/7/B",
               "https://x.atlassian.net/wiki/spaces/D/pages/8/C"]:
        problems.append(f"the per-line address list: {got}")
    if kept != ["https://x.atlassian.net/wiki/spaces/D/pages/9/OLD"]:
        problems.append(f"the empty first line did not keep the current list: {kept}")
    # probing the address (`probe_url`): 200 → ok, 401 → warn (sign-in may be needed), closed port → down
    import http.server
    import socket
    import threading

    class H(http.server.BaseHTTPRequestHandler):
        def do_HEAD(self):
            self.send_response(401 if self.path.startswith("/login") else 200)
            self.end_headers()

        def log_message(self, *a):
            pass
    srv = http.server.HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        closed = sock.getsockname()[1]
    try:
        states = [(cli.probe_url(u, timeout=3) or ("off",))[0]
                  for u in (base + "/page", base + "/login", f"http://127.0.0.1:{closed}/x")]
    finally:
        srv.shutdown()
    if states != ["ok", "warn", "down"]:
        problems.append(f"probe_url: {states} (expected ok, warn, down)")
    try:
        cli.parse_value(dict(q, type="url"), "https://x.atlassian.net/wiki/x/AbCd")
        problems.append("confluence-page: it accepted the short link")
    except ValueError:
        pass
    q = _schema_q("sonar-remote", "host")
    if cli.normalize(q, "sonarcloud.io") != ("sonarcloud.io", {}):
        problems.append("url-host: it rewrote a bare host too")
    # an older instance holds a page address (from before the cutting): the new instance's recommendation is still the root
    cfg = next(iter(sorted((root / ".alespec-plugins" / "instance").glob("*-testmo-*/config.json"))), None)
    if cfg:
        data = json.loads(cfg.read_text(encoding="utf-8"))
        data["plugin_settings"]["instance"] = "https://acme.testmo.net/projects/view/7"
        cfg.write_text(json.dumps(data, indent=2), encoding="utf-8")
        r = alespec(ctx, root, "plugin", "schema", "testmo", "--json")
        try:
            rec = {x["id"]: x.get("recommendation") for x in json.loads(r.stdout)["questions"]}.get("instance")
        except (ValueError, KeyError):
            rec = r.stdout[-300:]
        if rec != "https://acme.testmo.net":
            problems.append(f"it recommended the existing instance's page address, not the root: {rec!r}")
    # the jira plugin reports an HTML response (base_url set to a page address) naming the root
    spec = importlib.util.spec_from_file_location("jira_run_t0", ROOT / "prompts" / "plugins" / "jira" / "run.py")
    try:
        jr = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(jr)
        j = object.__new__(jr.Jira)
        j.base = "https://x.atlassian.net/jira/software/projects/SCRUM/boards/1/backlog"
        if "set it to https://x.atlassian.net" not in j._page_hint():
            problems.append(f"jira: the page-address notice is missing: {j._page_hint()!r}")
        j.base = "https://x.atlassian.net"
        if j._page_hint():
            problems.append("jira: it reported a page address for the root too")
    except Exception as e:   # noqa: BLE001 — the test's error goes to the log
        problems.append(f"loading jira run.py: {e}")
    return done(ctx, problems)


def _plugin_secret_prompt(ctx):
    """improve-list36 — in a terminal, at the end of `setup` it asks for a still-empty secret: the value typed
    goes into `.alespec-secrets/local.env` (the file is owner-only), it does not appear in the output; Enter
    skips it; an already set secret is not asked again, it only asks whether to use it (Enter: keep, `n`: the
    new one replaces it); the existing instance's value is the recommendation; non-interactively (`--answers`)
    it does not ask; after `secrets set` the affected instances' `check` runs; without a terminal `exit 2`."""
    problems = []
    root, err = _with_codes(ctx, ("webhook",))
    if err:
        return Result("fail", err)
    secret = "https://hooks.example/T0-very-secret-value"
    code, out = _pty_run(root, ["plugin", "setup", "webhook", "--no-check"],
                         {"Hová kötöd": "after_merge", "<AZONOSÍTÓ>": "TEAM_SLACK",
                          "TEAM_SLACK_WEBHOOK_URL": secret})
    if code != 0:
        problems.append(f"setup webhook (pty): exit {code}: {out[-600:]}")
    for needle in ("🔑", "TEAM_SLACK_WEBHOOK_URL", "✓ TEAM_SLACK_WEBHOOK_URL"):
        if needle not in out:
            problems.append(f"missing from the output: {needle!r}")
    if out.count(secret) > 1:          # the input is visible (the user's request): only the echo of the typing
        problems.append("the command printed the secret's value too")
    env = root / ".alespec-secrets" / "local.env"
    text = env.read_text(encoding="utf-8") if env.is_file() else ""
    if f"TEAM_SLACK_WEBHOOK_URL={secret}" not in text.splitlines():
        problems.append("the secret did not get into local.env")
    if env.is_file() and env.stat().st_mode & 0o077:
        problems.append(f"local.env is readable by others too: {oct(env.stat().st_mode)}")
    # an already set secret is not asked again: it asks whether to use it (Enter: keep); the existing
    # instance's value (the format) is the recommendation, with the instance's name
    code, out = _pty_run(root, ["plugin", "setup", "webhook", "--name", "chat2", "--no-check"],
                         {"Hová kötöd": "after_merge", "<AZONOSÍTÓ>": "TEAM_SLACK"})
    if "már be van állítva" not in out or "marad a meglévő" not in out:
        problems.append(f"it did not ask about the set secret: {out[-500:]}")
    if "a meglévő 01-webhook példány értéke" not in out:
        problems.append(f"it did not recommend the existing instance's value: {out[-800:]}")
    if f"TEAM_SLACK_WEBHOOK_URL={secret}" not in env.read_text(encoding="utf-8").splitlines():
        problems.append("the kept secret changed")
    # `setup` without a name when the code already has an instance: it asks first — `3` exits, nothing changes;
    # `1` → modifying the existing one (`update`) on the chosen instance
    before = sorted(x.name for x in (root / ".alespec-plugins" / "instance").iterdir())
    code, out = _pty_run(root, ["plugin", "setup", "webhook", "--no-check"], {"Újat adsz hozzá": "3"})
    if code != 0 or "01-webhook" not in out or "semmi sem változott" not in out \
            or sorted(x.name for x in (root / ".alespec-plugins" / "instance").iterdir()) != before:
        problems.append(f"setup next to the existing one (exit): exit {code}: {out[-500:]}")
    code, out = _pty_run(root, ["plugin", "setup", "webhook", "--no-check"],
                         {"Újat adsz hozzá": "1", "Melyiket módosítod": "2"})
    if code != 0 or "plugin update 02-chat2" not in out \
            or sorted(x.name for x in (root / ".alespec-plugins" / "instance").iterdir()) != before:
        problems.append(f"setup next to the existing one (modify): exit {code}: {out[-700:]}")
    code, out = _pty_run(root, ["plugin", "setup", "webhook", "--name", "chat3", "--no-check"],
                         {"Hová kötöd": "after_merge", "<AZONOSÍTÓ>": "OPS_CHAT"})
    if "OPS_CHAT_WEBHOOK_URL: " not in out or "kihagyva" not in out:
        problems.append(f"Enter did not skip the secret: {out[-400:]}")
    if "OPS_CHAT_WEBHOOK_URL=" in (env.read_text(encoding="utf-8") if env.is_file() else ""):
        problems.append("the skipped secret's line got in after all")
    # `secrets set`: asks for the empty one; asks about the set one — `n` → asks for the new one and replaces it; then the check
    secret2 = "https://hooks.example/T0-rotated"
    code, out = _pty_run(root, ["secrets", "set"], {"ezt használod?": "n", "TEAM_SLACK_WEBHOOK_URL": secret2,
                                                    "OPS_CHAT_WEBHOOK_URL": "https://hooks.example/ops"})
    if "✓ OPS_CHAT_WEBHOOK_URL" not in out or "✓ TEAM_SLACK_WEBHOOK_URL" not in out or "-chat3" not in out:
        problems.append(f"secrets set: {out[-600:]}")
    if out.count("https://hooks.example/ops") > 1 or out.count(secret2) > 1:
        problems.append("secrets set: the secret's value appeared in the output")
    lines = env.read_text(encoding="utf-8").splitlines()
    if f"TEAM_SLACK_WEBHOOK_URL={secret2}" not in lines or sum(x.startswith("TEAM_SLACK_WEBHOOK_URL=") for x in lines) != 1:
        problems.append("the replaced secret is not in one line with the new value")
    r = alespec(ctx, root, "secrets", "set")
    expect(r, 2, problems=problems, label="secrets set without a terminal")
    r = alespec(ctx, root, "plugin", "setup", "webhook", "--name", "chat4", "--answers",
                str(_answers_file(ctx, "wh", {"identifier": "CI_CHAT", "@run": "after_merge"})), "--yes", "--no-check")
    expect(r, 0, problems=problems, label="non-interactive")
    if "🔑" in r.stdout:
        problems.append("it asked for the secret non-interactively too")
    return done(ctx, problems)


def _pty_keys(root, keys, limit=60):
    """`./alespec` without parameters, in a terminal (pty): the keys in order (up, down, left, enter, esc, q
    or text), with a 0.4 s pause. → (exit code, the output without ANSI control sequences)."""
    import pty
    import select
    import signal
    import time
    codes = {"up": "\x1b[A", "down": "\x1b[B", "right": "\x1b[C", "left": "\x1b[D", "enter": "\r", "esc": "\x1b"}
    full = dict(os.environ, **GIT_ENV)
    full["ALESPEC_NO_MODEL"] = "1"
    full["ALESPEC_NO_URL_PROBE"] = "1"
    for k in ("CI", "AS_CI_RUN", "ALESPEC_NO_MENU", "ALESPEC_PROJECT"):
        full.pop(k, None)
    full.update({"COLUMNS": "100", "LINES": "40"})
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(str(root))
        os.execve(str(Path(root) / "alespec"), ["alespec"], full)
    out = []

    def drain(t):
        end = time.time() + t
        while time.time() < end:
            if select.select([fd], [], [], 0.05)[0]:
                try:
                    out.append(os.read(fd, 65536).decode("utf-8", "replace"))
                except OSError:
                    return
    drain(1.5)
    for k in keys:
        os.write(fd, codes.get(k, k).encode())
        drain(0.4)
    deadline = time.time() + limit
    code = None
    while time.time() < deadline:
        drain(0.3)
        done_pid, status = os.waitpid(pid, os.WNOHANG)
        if done_pid:
            code = os.waitstatus_to_exitcode(status)
            break
    if code is None:
        os.kill(pid, signal.SIGKILL)
        os.waitpid(pid, 0)
    return code, re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", "".join(out))


def _menu(ctx):
    """improve-list36 — `./alespec` without parameters, in a terminal: an English menu with arrow keys (the
    commands with a short description, the help line), the `plugin` subcommands, the installed codes, the
    instances; ←/Esc back, q quits (`exit 0`); Enter runs the selected one, printing the full command first;
    without a terminal, the help."""
    problems = []
    root, err = _with_codes(ctx, ("testmo",))
    if err:
        return Result("fail", err)
    code, out = _pty_keys(root, ["q"])
    for needle in ("plugin", "manage plugins", "secrets", "↑/↓ move", "←/Esc: back", "q: quit"):
        if needle not in out:
            problems.append(f"missing from the menu: {needle!r}")
    if code != 0:
        problems.append(f"q: exit {code}")
    # plugin › info: the installed codes with a tick; Enter opens the card, Enter after it is the code list again
    code, out = _pty_keys(root, ["enter", "down", "enter", "enter", "enter", "q"])
    card = out.split("plugin info agent", 1)[-1] if "plugin info agent" in out else ""     # the first code
    for needle in ("plugin › info", "testmo (command", "no instance yet"):
        if needle not in out:
            problems.append(f"plugin › info: missing {needle!r}")
    if not any(w in card for w in ("PARAMETERS", "PARAMÉTEREK")) or not any(w in card for w in ("ANCHORS", "ANCHOR")):
        problems.append(f"plugin › info: no card: {out[-600:]}")
    if "agent (agent" not in card.split("back to the menu", 1)[-1] or code != 0:
        problems.append(f"plugin › info: after the card it did not return to the code list (exit {code})")
    code, out = _pty_keys(root, ["enter", "down", "down", "enter", "esc", "esc", "q"])
    for needle in ("plugin › setup", "testmo", "Testmo: cases and results", "new instance"):
        if needle not in out:
            problems.append(f"plugin › setup: missing {needle!r}")
    if code != 0:
        problems.append(f"back, then q: exit {code}")
    idx = [n for n in ("plugin", "secrets", "doctor", "status", "gate", "test", "agent", "version")]
    code, out = _pty_keys(root, ["down"] * idx.index("version") + ["enter", "enter", "q"])
    if "→ ./alespec version" not in out or "ale-spec v" not in out:
        problems.append(f"version from the menu: {out[-400:]}")
    # after the command: Enter back to the menu (the main menu, on the `version` row), q quits
    after = out.split("back to the menu", 1)[-1] if "back to the menu" in out else ""
    if not after or "installed version" not in after or code != 0:
        problems.append(f"it did not return to the menu after the command (exit {code}): {out[-500:]}")
    # a group (the testmo `both` branch: two instances) is one row in the instance list, with the count; when
    # selected, the second level: "all 2 together" (→ `--group`), the members below it
    ans = {"identifier": "QA", "use": "both", "instance": "https://acme.testmo.net", "project_id": "7"}
    r = alespec(ctx, root, "plugin", "setup", "testmo", "--answers", str(_answers_file(ctx, "menu-grp", ans)), "--yes",
                "--no-check")
    expect(r, 0, problems=problems, label="setup testmo both")
    code, out = _pty_keys(root, ["enter", "down", "down", "down", "enter", "enter", "esc", "esc", "esc", "q"])
    for needle in ("testmo-1", "group of 2", "all 2 together"):
        if needle not in out:
            problems.append(f"plugin › update: missing from the group row {needle!r}: {out[-600:]}")
    code, out = _pty_keys(root, ["enter"] + ["down"] * 5 + ["enter", "enter", "enter", "enter", "q"])
    if "--group" not in out or out.count("enabled") + out.count("bekapcsolva") < 2:
        problems.append(f"plugin › enable › the group as a whole: {out[-600:]}")
    # back to where it started: the `plugin` level (the menu path and the subcommands)
    after = out.split("back to the menu", 1)[-1] if "back to the menu" in out else ""
    if "./alespec › plugin" not in after or "settings of an instance" not in after or code != 0:
        problems.append(f"after the plugin action it did not return to the plugin level (exit {code}): {out[-500:]}")
    r = alespec(ctx, root)
    if "Commands" not in r.stdout and "Parancsok" not in r.stdout:
        problems.append("without a terminal the help did not come")
    return done(ctx, problems)


def _setup_engine_training(ctx):
    """improve-list36 — in a training install the setup asks only the bare minimum: the engine accepts every
    recommendation itself (`auto: training`), and gives only the `TRAINING_ASK` questions (`"ask": true`) and
    the ones without a recommendation (`"invent": true` — the model makes it up); the LLD (`ref_lld`) goes to
    the model too; in a normal install and in section mode everything goes the old way."""
    import json
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    env = {"ALESPEC_SETUP_TRAINING": "1"}
    seen, asked, invented = [], [], []
    for _ in range(40):
        r = alespec(ctx, root, "setup-engine", "next", "--json", env=env)
        try:
            view = json.loads(r.stdout)
        except ValueError:
            problems.append(f"next --json: {r.stdout[-300:]} {r.stderr[-300:]}")
            break
        if view.get("done"):
            break
        seen.append(view["id"])
        if not view.get("training"):
            problems.append(f"{view['id']}: the training flag is missing from the view")
        (asked if view.get("ask") else invented).append(view["id"])
        value = {"overview": "Egy webshop kosár-szolgáltatása.", "language": "Java 21",
                 "framework": "Spring Boot"}.get(view["id"]) or view.get("recommendation") or {
            "ref_lld": "docs/lld.md", "architecture": "none — gyakorló projekt",
            "test_conventions": "not-yet — gyakorló projekt", "implement_checks": "none",
            "issue_project_code": "SHOP", "issue_customer_terms": "none"}.get(view["id"], "—")
        if view["id"] == "ref_lld":
            (root / "docs").mkdir(exist_ok=True)
            (root / "docs" / "lld.md").write_text("# LLD\n", encoding="utf-8")
        r = alespec(ctx, root, "setup-engine", "answer", view["id"], str(value), env=env)
        if r.returncode != 0:
            problems.append(f"answer {view['id']}={value!r}: {r.stdout[-200:]} {r.stderr[-200:]}")
            break
    if asked[:3] != ["overview", "language", "framework"]:
        problems.append(f"the questions asked: {asked} (expected: overview, language, framework)")
    if "ref_lld" not in invented:
        problems.append(f"the LLD is not the model's (invent): {invented}")
    if len(seen) > 12:
        problems.append(f"too many questions in training mode ({len(seen)}): {seen}")
    for q in ("vcs", "main_branch", "merge_type", "version"):
        if q in seen:
            problems.append(f"asked in training mode too: {q}")
    state = json.loads((root / ".alespec-requests" / "setup-state.json").read_text(encoding="utf-8"))
    if (state.get("auto") or {}).get("vcs") != "training":
        problems.append(f"the engine did not mark its own decision: {state.get('auto')}")
    # in a normal install the first question is vcs, without ask/invent
    root2, err = install(ctx, "hu", sub="normal")
    if err:
        return Result("fail", err)
    r = alespec(ctx, root2, "setup-engine", "next", "--json")
    try:
        view = json.loads(r.stdout)
        if view["id"] != "vcs" or "training" in view:
            problems.append(f"normal install: {view['id']}, {sorted(view)}")
    except (ValueError, KeyError):
        problems.append(f"normal next --json: {r.stdout[-200:]}")
    return done(ctx, problems)


def _plugin_groups(ctx):
    """improve-list36 — the several instances of one setup are a group (`.alespec-plugins/groups.json`): at
    the start setup warns that depending on the choice several instances are created (which one how many, on
    which points); setup writes the group, `list` shows it; `update --group` asks the shared question once and
    writes it into all three instances, the per-instance one only where it applies; in a terminal a group
    member's update asks, and setup next to an existing one offers the group first; `rename` rewrites it,
    `delete` removes the name (at one member the group, when empty the file, ceases to exist); in a terminal
    deleting a group member asks (only this / the whole group / nothing), `delete --group` deletes the whole
    group; doctor reports a non-existent member."""
    import json
    problems = []
    root, err = _with_codes(ctx, ("jira",))
    if err:
        return Result("fail", err)
    gfile = root / ".alespec-plugins" / "instance" / "groups.json"
    ans = {"role": "follow", "base_url": "https://acme.atlassian.net", "deployment": "cloud",
           "identifier": "ACME", "project_key": "ZZ"}
    r = alespec(ctx, root, "plugin", "setup", "jira", "--answers", str(_answers_file(ctx, "grp", ans)), "--yes",
                "--no-check")
    expect(r, 0, "több példányt is létrehozhat", "follow", "3 példány", "1 példány", "jira-done (after_merge)",
           "a(z) jira-1 csoport", problems=problems, label="setup jira follow")
    names = sorted(f.name for f in (root / ".alespec-plugins" / "instance").glob("*-jira-*"))
    groups = json.loads(gfile.read_text(encoding="utf-8")).get("groups") if gfile.is_file() else None
    if groups != [{"id": "jira-1", "code": "jira", "choice": "follow", "instances": names}]:
        return Result("fail", f"groups.json: {groups!r} (instances: {names})")
    r = alespec(ctx, root, "plugin", "list")
    expect(r, 0, "CSOPORTOK", "jira-1 (jira, follow): " + ", ".join(names), problems=problems, label="list")
    read, move, done_ = names
    r = alespec(ctx, root, "plugin", "update", move, "--group", "--set", "base_url=https://other.atlassian.net",
                "--set", "project_key=QQ", "--no-check")
    expect(r, 0, problems=problems, label="update --group --set")
    for n in names:
        st = _cfg(root, n).get("plugin_settings", {})
        if st.get("base_url") != "https://other.atlassian.net":
            problems.append(f"{n}: the group's shared address did not change: {st.get('base_url')!r}")
    if _cfg(root, move)["plugin_settings"].get("project_key") != "QQ":
        problems.append("the jira-move project key did not change")
    if _cfg(root, read)["plugin_settings"].get("project_key") != "QQ":
        problems.append("jira-read did not get the shared project key (its brainstorm search is scoped by it)")
    if _cfg(root, done_)["plugin_settings"].get("project_key") not in (None, ""):
        problems.append("jira-done got the value of a question that does not apply to it")
    code, out = _pty_run(root, ["plugin", "update", read, "--no-check"], {"csoport tagja": ""})
    if code != 0 or ", ".join(names) not in out:
        problems.append(f"the group member's update did not take the whole group: exit {code}: {out[-600:]}")
    code, out = _pty_run(root, ["plugin", "setup", "jira", "--no-check"],
                         {"Újat adsz hozzá": "1", "Melyiket módosítod": "1"})
    if code != 0 or "--group" not in out or "jira-1" not in out:
        problems.append(f"setup next to the existing one did not offer the group: exit {code}: {out[-600:]}")
    if sorted(f.name for f in (root / ".alespec-plugins" / "instance").glob("*-jira-*")) != names:
        problems.append("modifying the group created a new instance")
    new_done = done_.split("-", 1)[0] + "-jira-close"
    r = alespec(ctx, root, "plugin", "rename", done_, "jira-close")
    expect(r, 0, problems=problems, label="rename")
    g = json.loads(gfile.read_text(encoding="utf-8"))["groups"][0]["instances"]
    if g != [read, move, new_done]:
        problems.append(f"rename did not rewrite the group: {g}")
    # doctor reports the non-existent member
    bad = {"groups": [{"id": "jira-1", "code": "jira", "choice": "follow", "instances": [read, move, new_done,
                                                                                       "77-ghost"]}]}
    saved = gfile.read_text(encoding="utf-8")
    gfile.write_text(json.dumps(bad), encoding="utf-8")
    r = alespec(ctx, root, "doctor")
    if "77-ghost" not in r.stdout + r.stderr:
        problems.append(f"doctor did not report the non-existent group member: {(r.stdout + r.stderr)[-500:]}")
    gfile.write_text(saved, encoding="utf-8")
    # in a terminal deleting a group member asks: only this / the whole group / nothing — here: nothing
    code, out = _pty_run(root, ["plugin", "unset", read], {"Mit veszel le": "3"})
    if "egész csoportot" not in out or not (root / ".alespec-plugins" / "instance" / read).is_dir():
        problems.append(f"deleting the group member did not ask, or deleted anyway: {out[-500:]}")
    r = alespec(ctx, root, "plugin", "unset", read, "--yes")
    expect(r, 0, "csoportban maradt", problems=problems, label="delete 1")
    r = alespec(ctx, root, "plugin", "unset", move, "--yes")
    expect(r, 0, "megszűnt", problems=problems, label="delete 2")
    if gfile.exists():
        problems.append("groups.json remained after the group shrank to one member")
    alespec(ctx, root, "plugin", "unset", new_done, "--yes")
    # the whole group at once: `--group --yes`, and choice 2 in a terminal
    for how in ("flag", "pty"):
        r = alespec(ctx, root, "plugin", "setup", "jira", "--answers", str(_answers_file(ctx, "grp2", ans)), "--yes",
                    "--no-check")
        fresh = sorted(f.name for f in (root / ".alespec-plugins" / "instance").glob("*-jira-*"))
        if len(fresh) != 3 or not gfile.is_file():
            problems.append(f"{how}: the next setup: {fresh}")
            break
        if how == "flag":
            r = alespec(ctx, root, "plugin", "unset", fresh[1], "--group", "--yes")
            expect(r, 0, "megszűnt", problems=problems, label="delete --group")
        else:
            code, out = _pty_run(root, ["plugin", "unset", fresh[0]], {"Mit veszel le": "2", "Leveszed": "i"})
        left = sorted(f.name for f in (root / ".alespec-plugins" / "instance").glob("*-jira-*"))
        if left or gfile.exists():
            problems.append(f"{how}: left after deleting the whole group: {left}, groups.json: {gfile.exists()}")
    return done(ctx, problems)


def _plugin_reuse_previous(ctx):
    """improve-list36 — a new instance next to an already set up code: the questions' recommendations are the
    earlier instances' values, first those of the same role (the same name without the sequence number, e.g.
    `jira-move`) — the address, the project key, the statuses, and the `sets` question (where it runs) too;
    accepted with Enter, the new instance gets the same."""
    import json
    problems = []
    root, err = _with_codes(ctx, ("jira",))
    if err:
        return Result("fail", err)
    ans = {"role": "follow", "base_url": "https://acme.atlassian.net", "deployment": "cloud",
           "identifier": "ACME", "project_key": "ZZ", "transition_map.after_cycle_open": "Custom Spec"}
    r = alespec(ctx, root, "plugin", "setup", "jira", "--answers", str(_answers_file(ctx, "reuse", ans)), "--yes",
                "--no-check")
    expect(r, 0, problems=problems, label="the first jira setup")
    old = {re.sub(r"^\d+-", "", f.name): f.name for f in (root / ".alespec-plugins" / "instance").glob("*-jira-*")}
    if set(old) != {"jira-read", "jira-move", "jira-done"}:
        return Result("fail", f"the instances: {sorted(old.values())}")
    r = alespec(ctx, root, "plugin", "update", old["jira-move"], "--set", "where=local", "--no-check")
    expect(r, 0, problems=problems, label="update where=local")
    code, out = _pty_run(root, ["plugin", "setup", "jira", "--no-check"], {"Újat adsz hozzá": "2"})
    if code != 0:
        problems.append(f"the second setup: exit {code}: {out[-800:]}")
    new = {re.sub(r"^\d+-", "", f.name): f.name for f in (root / ".alespec-plugins" / "instance").glob("*-jira-*")
           if f.name not in old.values()}
    if set(new) != {"jira-read", "jira-move", "jira-done"}:
        return Result("fail", f"the new instances: {sorted(new.values())}: {out[-800:]}")
    for role in new:
        a = _cfg(root, old[role]).get("plugin_settings", {})
        b = _cfg(root, new[role]).get("plugin_settings", {})
        for key in ("base_url", "user_env", "token_env", "project_key", "transition_map", "skip_in_ci",
                    "only_in_ci"):
            if a.get(key) != b.get(key):
                problems.append(f"{new[role]}.{key}: {b.get(key)!r} (the old {old[role]}: {a.get(key)!r})")
    if not _cfg(root, new["jira-move"]).get("plugin_settings", {}).get("skip_in_ci"):
        problems.append("the new jira-move did not inherit the old jira-move's `where=local`")
    if _cfg(root, new["jira-read"]).get("plugin_settings", {}).get("skip_in_ci"):
        problems.append("the new jira-read got jira-move's `where=local`, not that of the same role")
    if "a meglévő" not in out:
        problems.append(f"at the question it did not print which instance's value it is: {out[-600:]}")
    return done(ctx, problems)


def _plugin_schema(ctx):
    """improve-list36 — `./alespec plugin schema <code> --json`: the setup's questions for the agent (the
    fan-out, the secret identifier's recommendation, the questions' text in the project language, the
    recommendation); from its answers `plugin setup <code> --answers … --yes` writes an instance
    non-interactively; a code that is not installed → `exit 2`."""
    import json
    problems = []
    root, err = _with_codes(ctx, ("testmo",))
    if err:
        return Result("fail", err)
    r = alespec(ctx, root, "plugin", "schema", "testmo", "--json")
    try:
        data = json.loads(r.stdout)
    except ValueError:
        return done(ctx, [f"schema --json: {r.stdout[-300:]} {r.stderr[-300:]}"])
    ids = [q["id"] for q in data.get("questions", [])]
    if data.get("fanout", {}).get("id") != "use" or "instance" not in ids or not data.get("identifier"):
        problems.append(f"the schema: fanout {data.get('fanout', {}).get('id')}, {ids[:5]}, {data.get('identifier')}")
    tok = next((q for q in data["questions"] if q["id"] == "token_env"), {})
    if not str(tok.get("recommendation", "")).endswith("_TOKEN") or "secrets set" not in tok.get("note", ""):
        problems.append(f"token_env: {tok}")
    inst = next((q for q in data["questions"] if q["id"] == "instance"), {})
    if not inst.get("label") or (inst.get("normalize") or {}).get("keep") != "origin" \
            or "_invalid" in (inst.get("normalize") or {}):
        problems.append(f"instance: {inst}")
    answers = {"use": "results", "identifier": "QA", "instance": "https://acme.testmo.net/projects/view/3"}
    r = alespec(ctx, root, "plugin", "setup", "testmo", "--answers", str(_answers_file(ctx, "sch", answers)),
                "--yes", "--no-check")
    expect(r, 0, problems=problems, label="setup with the schema's answers")
    # the existing instance's value is the next setup's recommendation (with the instance's name)
    r = alespec(ctx, root, "plugin", "schema", "testmo", "--json")
    inst = next((q for q in json.loads(r.stdout)["questions"] if q["id"] == "instance"), {})
    if inst.get("recommendation") != "https://acme.testmo.net" or not inst.get("from_instance"):
        problems.append(f"the existing instance's address is not the recommendation: {inst}")
    r = alespec(ctx, root, "plugin", "schema", "zap", "--json")
    expect(r, 2, "install-plugin", problems=problems, label="code not installed")
    return done(ctx, problems)


def _plugin_advanced_skip(ctx):
    """In a terminal the advanced questions are offered in one question; Enter (`N`) skips them all, and each
    still takes its recommended value, the one detected from the project too: in a Maven project the
    `sonar-local` scanner command is the `mvn` one, without the question being asked."""
    import json
    problems = []
    root, err = _with_codes(ctx, ("sonar-local",))
    if err:
        return Result("fail", err)
    (root / "pom.xml").write_text("<project><modelVersion>4.0.0</modelVersion></project>\n", encoding="utf-8")
    code, out = _pty_run(root, ["plugin", "setup", "sonar-local", "--name", "sonar-adv", "--no-check"],
                         {"Haladó beállítások": ""})
    if code != 0:
        problems.append(f"setup sonar-local (pty): exit {code}: {out[-600:]}")
    if "Haladó beállítások" not in out:
        problems.append("the advanced question was not offered")
    if "Scanner" in out or "scanner-parancs" in out.lower():
        problems.append(f"a skipped advanced question was asked: {out[-600:]}")
    cfgs = sorted(root.glob(".alespec-plugins/instance/*-sonar-adv/config.json"))
    cfg = json.loads(cfgs[0].read_text(encoding="utf-8")) if cfgs else {}
    cmd = (cfg.get("plugin_settings") or {}).get("scanner_command", "")
    if not cmd.startswith("mvn -B sonar:sonar"):
        problems.append(f"the skipped question did not take the detected value: {cmd!r}")
    return done(ctx, problems)


def _plugin_conventions_keep(ctx):
    """`plugin setup` writes a reference row of `conventions.md` only if the value (the list of pointers)
    changed: the same URL → the row stays with its explanatory tail, and is not listed among the changed
    rows; another URL → only that row is replaced; the end of the file (the closing empty line too) stays. The
    setup binds the `design-input` instance to the brainstorm's question anchor, and `update` brings an instance
    without it back to the role's anchors."""
    import json
    problems = []
    root, err = _with_codes(ctx, ("confluence-docbridge",))
    if err:
        return Result("fail", err)
    lld = "https://x.atlassian.net/wiki/spaces/D/pages/1/LLD"
    conv = ("# Projekt konvenciók\n\n**Konvenciók formátuma:** 10\n\n## Projekt referenciák\n\n"
            f"- **LLD (Low Level Design):** {lld} — az időszolgáltatás terve, a `design-input` olvassa.\n"
            "- **HLD (High Level Design):** nincs\n\n## Más\n\nszöveg\n\n")
    path = root / "conventions.md"
    path.write_text(conv, encoding="utf-8")
    ans = {"identifier": "ATLASSIAN", "use": "design-input", "conventions:lld": [lld]}
    r = alespec(ctx, root, "plugin", "setup", "confluence-docbridge", "--answers",
                str(_answers_file(ctx, "keep", ans)), "--yes", "--no-check")
    expect(r, 0, "✓", problems=problems, label="setup, the same LLD")
    if path.read_text(encoding="utf-8") != conv:
        problems.append("`conventions.md` changed even with the same LLD")
    if "conventions.md: LLD" in (r.stdout or ""):
        problems.append("the unchanged LLD row is listed among the changed rows")
    # an instance made by an older code version: without the brainstorm's question anchor
    cfgs = sorted(root.glob(".alespec-plugins/instance/01-docbridge-design-input/config.json"))
    cfg = json.loads(cfgs[0].read_text(encoding="utf-8")) if cfgs else {}
    if "brainstorm_sources" not in [e.get("point") for e in cfg.get("run") or []]:
        problems.append("setup did not bind the design-input instance to brainstorm_sources")
    if cfgs:
        cfg["run"] = [e for e in cfg["run"] if e.get("point") != "brainstorm_sources"]
        cfgs[0].write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
    ans = {"conventions:lld": ["https://x.atlassian.net/wiki/spaces/D/pages/2/LLD-v2"]}
    r = alespec(ctx, root, "plugin", "update", "01-docbridge-design-input", "--answers",
                str(_answers_file(ctx, "keep2", ans)), "--yes", "--no-check")
    expect(r, 0, problems=problems, label="update, new LLD")
    cfg = json.loads(cfgs[0].read_text(encoding="utf-8")) if cfgs else {}
    if [e.get("point") for e in cfg.get("run") or []][:1] != ["brainstorm_sources"]:
        problems.append(f"update did not bring the role's anchors back: {cfg.get('run')}")
    got = path.read_text(encoding="utf-8")
    want = conv.replace(f"{lld} — az időszolgáltatás terve, a `design-input` olvassa.",
                        "https://x.atlassian.net/wiki/spaces/D/pages/2/LLD-v2")
    if got != want:
        problems.append(f"after the new LLD the file changed in more than that row: {got[-300:]!r}")
    return done(ctx, problems)


CASES = [
    ("alespec-cli/help", _help),
    ("alespec-cli/wrapper-branches", _wrapper_branches),
    ("alespec-cli/level1", _level1),
    ("alespec-cli/shared-file", _shared_file),
    ("alespec-cli/plugin-setup-all", _plugin_setup_all),
    ("alespec-cli/plugin-manage", _plugin_manage),
    ("alespec-cli/plugin-conventions-lines", _plugin_conventions_lines),
    ("alespec-cli/setup-engine-instance-lines", _setup_engine_instance_lines),
    ("alespec-cli/plugin-update-set", _plugin_update_set),
    ("alespec-cli/plugin-conventions-keep", _plugin_conventions_keep),
    ("alespec-cli/plugin-advanced-skip", _plugin_advanced_skip),
    ("alespec-cli/plugin-jira-root", _plugin_jira_root),
    ("alespec-cli/plugin-url-normalize", _plugin_url_normalize),
    ("alespec-cli/plugin-detect-fallback", _plugin_detect_fallback),
    ("alespec-cli/plugin-locate-prefix", _plugin_locate_prefix),
    ("alespec-cli/plugin-secret-prompt", _plugin_secret_prompt),
    ("alespec-cli/plugin-reuse-previous", _plugin_reuse_previous),
    ("alespec-cli/plugin-groups", _plugin_groups),
    ("alespec-cli/menu", _menu),
    ("alespec-cli/setup-engine-training", _setup_engine_training),
    ("alespec-cli/plugin-schema", _plugin_schema),
    ("alespec-cli/ci-agent-registry", _ci_agent_registry),
    ("alespec-cli/agent-default", _agent_default),
    ("alespec-cli/agent-model-calls", _agent_model_calls),
    ("alespec-cli/agent-m9-tty", _agent_m9_tty),
    ("alespec-cli/doctor-secrets", _doctor_secrets),
    ("alespec-cli/test-latest", _test_latest),
    ("alespec-cli/setup-engine", _setup_engine),
]
