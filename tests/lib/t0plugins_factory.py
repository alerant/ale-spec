"""T0/scripts — the factory plugins (`command`, `semgrep`, `mcp`, `agent`) from the repo's
`prompts/plugins/`, through the point runner (`plugin-run.py`), without a token.

The code folder is the real source (`AS_PLUGIN_CODE_DIR=<repo>/prompts/plugins`); the instances are in the
trial project's `.alespec-plugins/<NN>-<name>/config.json`. The `semgrep` container comes from a fake
`podman` (at the front of `PATH`), which writes a ready SARIF to the requested place.
"""

import json
import os
import sys
from pathlib import Path

from .t0scripts import ROOT, done, expect
from .t0plugins import ROUND, _instance, _project, _result, _run

PLUGINS = ROOT / "prompts" / "plugins"
PY = sys.executable

FAKE_PODMAN = r'''#!{py}
"""Fake podman: based on `-v <root>:/src` and `--output /src/...` it copies the FAKE_SARIF file to the
requested place; it writes the command line into FAKE_LOG."""
import os, sys, shutil
args = sys.argv[1:]
with open(os.environ["FAKE_LOG"], "a", encoding="utf-8") as fh:
    fh.write(" ".join(args) + "\n")
root = None
for i, a in enumerate(args):
    if a == "-v":
        root = args[i + 1].split(":/src")[0]
out = args[args.index("--output") + 1]
dest = os.path.join(root, out[len("/src/"):])
shutil.copyfile(os.environ["FAKE_SARIF"], dest)
print("fake semgrep scan done")
'''


def _sarif(line=12, score="8.1", extra=True):
    """One `owasp-top-ten` finding (`security-severity` → high) and one low (`note`)."""
    results = [{
        "ruleId": "python.lang.security.audit.formatted-sql-query.formatted-sql-query",
        "level": "error",
        "message": {"text": "Detected possible formatted SQL query. Use parameterized queries."},
        "locations": [{"physicalLocation": {"artifactLocation": {"uri": "app.py"},
                                            "region": {"startLine": line}}}],
        "partialFingerprints": {"primaryLocationLineHash": "a1b2c3d4e5f6"},
        "properties": {"security-severity": score},
    }]
    if extra:
        results.append({
            "ruleId": "python.lang.best-practice.open-never-closed",
            "level": "note",
            "message": {"text": "file object opened without a context manager"},
            "locations": [{"physicalLocation": {"artifactLocation": {"uri": "util.py"},
                                                "region": {"startLine": 3}}}],
        })
    return {"version": "2.1.0", "runs": [{"tool": {"driver": {"name": "Semgrep OSS", "rules": []}},
                                          "results": results}]}


def _fakebin(ctx, name="fakebin"):
    d = ctx.workdir / name
    d.mkdir(parents=True, exist_ok=True)
    p = d / "podman"
    p.write_text(FAKE_PODMAN.replace("{py}", PY), encoding="utf-8")
    p.chmod(0o755)
    return d


def _pr(ctx, root, *args, env=None):
    return _run(ctx, root, PLUGINS, *args, env=env)


# ── command ─────────────────────────────────────────────────────────────────────

def _command_two_instances(ctx):
    """E5b, E5e — two instances of `command` (`03-lint`, `04-typecheck`) with separate configs, in separate
    `out_dir`s, run in order: exit code 0 is `PASS`, non-0 is `FAIL_FIXABLE` with one item
    (the output in the report); the item's `id` is the same in two rounds; `check`: all right → `PASS`,
    missing program / empty `cmd` → `FAIL_FATAL` with the action; `skip_in_ci` on CI is `SKIPPED`."""
    problems = []
    root, _ = _project(ctx)
    ok_cmd = f'"{PY}" -c "print(\'lint clean\')"'
    bad_cmd = f'"{PY}" -c "import sys; print(\'app.py:1: type error\'); sys.exit(3)"'
    _instance(root, "03-lint", "command", run=[("validate_scan", 20)], settings={"cmd": ok_cmd})
    _instance(root, "04-typecheck", "command", run=[("validate_scan", 25)], settings={"cmd": bad_cmd})
    ids = []
    for n, rnd in enumerate((ROUND, ROUND.replace("round-01", "round-02")), 1):
        (root / rnd).mkdir(parents=True, exist_ok=True)
        r = _pr(ctx, root, "--point", "validate_scan", "--round-dir", rnd)
        expect(r, 1, "03-lint (command, command): PASS — command succeeded",
               "04-typecheck (command, command): FAIL_FIXABLE", 'failure-counter --failed-item: "04-typecheck: cmd:04-typecheck:',
               problems=problems, label=f"round {n}")
        base = root / rnd / "plugins/validate_scan"
        try:
            summary = json.loads((base / "plugin-run-summary.json").read_text(encoding="utf-8"))
            order = [x["instance"] for x in summary["results"]]
            if order != ["03-lint", "04-typecheck"]:
                problems.append(f"round {n}: the order {order}")
            res = _result(root, f"{rnd}/plugins/validate_scan/04-typecheck/result.json")
            ids.append([it["id"] for it in res["items"]])
            if "command-output.log" not in res.get("reports", []):
                problems.append(f"round {n}: the report is not in `reports`")
            log = (base / "04-typecheck/command-output.log").read_text(encoding="utf-8")
            if "app.py:1: type error" not in log or "exit code 3" not in log:
                problems.append(f"round {n}: the output / the exit code is not in the report: {log[-200:]!r}")
            if "lint clean" not in (base / "03-lint/command-output.log").read_text(encoding="utf-8"):
                problems.append(f"round {n}: 03-lint's report is not its own output")
        except (OSError, ValueError, KeyError) as e:
            problems.append(f"round {n}: the response / the summary is not readable: {e}")
    if len(ids) == 2 and (len(ids[0]) != 1 or ids[0] != ids[1]):
        problems.append(f"the item id is not single and not stable: {ids}")
    r = _pr(ctx, root, "--check", "03-lint")
    expect(r, 0, "03-lint: PASS", problems=problems, label="check, all right")
    _instance(root, "05-gone", "command", settings={"cmd": "no-such-program-xyz --all"})
    r = _pr(ctx, root, "--check", "05-gone")
    expect(r, 2, "FAIL_FATAL", "no-such-program-xyz", "./alespec plugin update 05-gone",
           problems=problems, label="check, missing program")
    _instance(root, "06-empty", "command")
    r = _pr(ctx, root, "--check", "06-empty")
    expect(r, 2, "FAIL_FATAL", "./alespec plugin update 06-empty", problems=problems, label="check, empty cmd")
    _instance(root, "07-local", "command", run=[("after_merge", 10)], settings={"cmd": bad_cmd, "skip_in_ci": True})
    r = _pr(ctx, root, "--point", "after_merge", "--cycle-dir", "specs/cycle-01-x", "--no-model", env={"CI": "true"})
    expect(r, 0, "07-local (command, command): SKIPPED — skipped in CI", problems=problems, label="skip_in_ci")
    return done(ctx, problems)


# ── semgrep ─────────────────────────────────────────────────────────────────────

def _semgrep(ctx):
    """E5b — `semgrep` on a planted `owasp-top-ten` finding (the fake `podman`'s SARIF) is
    `FAIL_FIXABLE`, the item's `id` stays the same after the line moves; a finding below the threshold
    only in the report (`PASS`); without a container runtime `FAIL_FATAL` with the `instructions`,
    `check` too; unreadable SARIF → `FAIL_FATAL`."""
    problems = []
    root, _ = _project(ctx)
    fake = _fakebin(ctx)
    sarif = ctx.workdir / "canned.sarif"
    flog = ctx.workdir / "podman.log"
    env = {"PATH": f"{fake}{os.pathsep}{os.environ.get('PATH', '')}", "FAKE_SARIF": str(sarif), "FAKE_LOG": str(flog)}
    _instance(root, "05-semgrep", "semgrep", run=[("validate_scan", 30)])
    ids = []
    for n, (line, rnd) in enumerate(((12, "round-01"), (40, "round-02")), 1):
        sarif.write_text(json.dumps(_sarif(line=line)), encoding="utf-8")
        rd = ROUND.replace("round-01", rnd)
        (root / rd).mkdir(parents=True, exist_ok=True)
        r = _pr(ctx, root, "--point", "validate_scan", "--round-dir", rd, env=env)
        expect(r, 1, "05-semgrep (semgrep, command): FAIL_FIXABLE", "formatted-sql-query",
               problems=problems, label=f"above threshold, round {n}")
        try:
            res = _result(root, f"{rd}/plugins/validate_scan/05-semgrep/result.json")
            ids.append([it["id"] for it in res.get("items", [])])
            report = (root / rd / "plugins/validate_scan/05-semgrep/semgrep-report.md").read_text(encoding="utf-8")
            if "open-never-closed" not in report:
                problems.append(f"round {n}: the finding below the threshold is not in the report")
        except (OSError, ValueError) as e:
            problems.append(f"round {n}: the response is not readable: {e}")
    if len(ids) == 2 and (len(ids[0]) != 1 or ids[0] != ids[1] or not ids[0][0].startswith("semgrep:")):
        problems.append(f"the item id is not single / not stable when the line moves: {ids}")
    if "p/owasp-top-ten" not in (flog.read_text(encoding="utf-8") if flog.is_file() else ""):
        problems.append("the scan did not start with the `owasp-top-ten` rule set")
    # below threshold
    _instance(root, "05-semgrep", "semgrep", run=[("validate_scan", 30)], settings={"threshold": "critical"})
    rd = ROUND.replace("round-01", "round-03")
    (root / rd).mkdir(parents=True, exist_ok=True)
    r = _pr(ctx, root, "--point", "validate_scan", "--round-dir", rd, env=env)
    expect(r, 0, "05-semgrep (semgrep, command): PASS", "semgrep-report.md", problems=problems, label="below threshold")
    report = root / rd / "plugins/validate_scan/05-semgrep/semgrep-report.md"
    if not report.is_file() or "formatted-sql-query" not in report.read_text(encoding="utf-8"):
        problems.append("below threshold: the finding is not in the report")
    # olvashatatlan SARIF
    sarif.write_text("{not json", encoding="utf-8")
    rd = ROUND.replace("round-01", "round-04")
    (root / rd).mkdir(parents=True, exist_ok=True)
    r = _pr(ctx, root, "--point", "validate_scan", "--round-dir", rd, env=env)
    expect(r, 2, "FAIL_FATAL", "no readable SARIF", problems=problems, label="unreadable SARIF")
    # without a container runtime
    empty = ctx.workdir / "emptybin"
    empty.mkdir(exist_ok=True)
    rd = ROUND.replace("round-01", "round-05")
    (root / rd).mkdir(parents=True, exist_ok=True)
    r = _pr(ctx, root, "--point", "validate_scan", "--round-dir", rd, env={"PATH": str(empty)})
    expect(r, 2, "05-semgrep (semgrep, command): FAIL_FATAL", "no container runtime", "Install podman or docker",
           problems=problems, label="no podman / docker")
    r = _pr(ctx, root, "--check", "05-semgrep", env={"PATH": str(empty)})
    expect(r, 2, "FAIL_FATAL", "Install podman or docker", problems=problems, label="check, no runtime")
    r = _pr(ctx, root, "--check", "05-semgrep", env=env)
    expect(r, 0, "05-semgrep: PASS", "podman", problems=problems, label="check, runtime present")
    return done(ctx, problems)


# ── mcp / agent ─────────────────────────────────────────────────────────────────

def _shape(ctx):
    """E4, E5f, E5g, E19, E21 — the four factory plugins pass `validate` and `selftest`
    (`mcp` / `agent`: only the shape); `agent.md` states that the subagent runs no
    command; the `lang/` folder of `prompts/plugins/*` holds only the setting texts (`lang/{hu,en}/setup.json`),
    and every `description` is ASCII."""
    problems = []
    for name, typ in (("command", "command"), ("semgrep", "command"), ("mcp", "mcp"), ("agent", "agent"),
                      ("knowledge-base", "mcp")):
        d = PLUGINS / name
        r = _run(ctx, ctx.workdir, PLUGINS, "validate", str(d), script="plugin_loader.py")
        version = json.loads((d / "plugin.json").read_text(encoding="utf-8"))["version"]
        expect(r, 0, f"`{name}` ({typ}, {version})", problems=problems, label=f"validate {name}")
        r = _run(ctx, ctx.workdir, PLUGINS, "selftest", str(d), script="plugin_loader.py")
        expect(r, 0, *(["az alak rendben"] if typ != "command" else []), problems=problems, label=f"selftest {name}")
        for rel in ("setup.json", "lang/hu/setup.json", "lang/en/setup.json"):
            if not (d / rel).is_file():
                problems.append(f"{name}: no `{rel}`")
        if (d / "setup_plugin.md").exists():
            problems.append(f"{name}: the old `setup_plugin.md` remained")
    # multi-role code (the `defaults` role is empty): the install-time self-test is not "would not run on this machine" —
    # the setting comes from the instance (live trial: the scary warning of `install-plugin.sh`)
    for name in ("confluence-docbridge", "jira"):
        r = _run(ctx, ctx.workdir, PLUGINS, "selftest", str(PLUGINS / name), script="plugin_loader.py")
        expect(r, 0, "a kód rendben", f"./alespec plugin setup {name}", problems=problems, label=f"selftest {name}")
        if "nem futna" in (r.stdout or ""):
            problems.append(f"{name}: the missing setting showed up as a machine error")
    agent = (PLUGINS / "agent" / "agent.md").read_text(encoding="utf-8")
    for needle in ("You run no commands", "You write only inside `out_dir`", "Stable `id`"):
        if needle not in agent:
            problems.append(f"agent.md: missing: {needle!r}")
    mcp = (PLUGINS / "mcp" / "mcp.md").read_text(encoding="utf-8")
    for needle in ("--resume", "Stable `id`", ".mcp.json", "check_tool",
                   "`tools`", "`max_calls`", "mcp-reply-<n>", "Check the settings yourself (the runner does not)",
                   "those of the list that the\n  server offers in this session"):
        if needle not in mcp:
            problems.append(f"mcp.md: missing: {needle!r}")
    mcp_defaults = json.loads((PLUGINS / "mcp" / "plugin.json").read_text(encoding="utf-8"))
    if (mcp_defaults["defaults"].get("plugin_settings") or {}).get("max_calls") != 10:
        problems.append("mcp: the `max_calls` default is not 10")
    if (PLUGINS / "mcp" / "examples").exists():
        problems.append("mcp/examples: the samples were replaced by the `knowledge-base` plugin")
    for lang in ("hu", "en"):
        intro = json.loads((PLUGINS / "mcp" / "lang" / lang / "setup.json").read_text(encoding="utf-8"))["intro"]
        if "`knowledge-base`" not in intro:
            problems.append(f"mcp/lang/{lang}/setup.json: does not recommend the `knowledge-base` plugin")
    kb_dir = PLUGINS / "knowledge-base"
    kb = json.loads((kb_dir / "plugin.json").read_text(encoding="utf-8"))
    want = ["brainstorm_sources", "cycle_open_sources", "spec_sources", "plan_code_sources", "plan_test_sources", "implement_sources",
            "validate_scan"]
    if [r["point"] for r in kb["defaults"]["run"]] != want:
        problems.append(f"knowledge-base: the default wiring {[r['point'] for r in kb['defaults']['run']]}")
    if kb["defaults"]["plugin_settings"].get("skip_in_ci") is not True:
        problems.append("knowledge-base: the `skip_in_ci` default is not true")
    rule = (kb_dir / "mcp.md").read_text(encoding="utf-8")
    for needle in ("**Céges tudásbázis:**", "**Company knowledge base:**", "Megadott oldalak", "Given pages", "page-fetch tool",
                   "Do not assume a tool or a query language",
                   "kb-sources.md", "### `validate_scan`", "Stable `id`", "`max_calls`", "--resume",
                   "Check the settings yourself (the runner does not)", "on_fatal: ask", "never change the config"):
        if needle not in rule:
            problems.append(f"knowledge-base/mcp.md: missing: {needle!r}")
    for point in want[:-1]:
        if f"`{point}`" not in rule:
            problems.append(f"knowledge-base/mcp.md: no task at the {point} point")
    agent_defaults = json.loads((PLUGINS / "agent" / "plugin.json").read_text(encoding="utf-8"))["defaults"]
    if "subagent" in (agent_defaults.get("plugin_settings") or {}):
        problems.append("agent: `subagent` must not have a default")
    for d in sorted(p for p in PLUGINS.iterdir() if p.is_dir()):
        if (d / "lang").is_dir():
            extra = sorted(f.relative_to(d).as_posix() for f in (d / "lang").rglob("*") if f.is_file())
            if extra != ["lang/en/setup.json", "lang/hu/setup.json"]:
                problems.append(f"{d.name}: the `lang/` folder holds something else too: {extra}")
        mf = d / "plugin.json"
        if mf.is_file():
            try:
                desc = json.loads(mf.read_text(encoding="utf-8")).get("description")
            except ValueError:
                problems.append(f"{d.name}: plugin.json is not readable")
                continue
            if not isinstance(desc, str) or not desc.isascii():
                problems.append(f"{d.name}: the `description` is not ASCII text")
    return done(ctx, problems)


def _mcp_resume(ctx):
    """E5f — an `mcp` instance on the point runner: asks for a call (`exit 3`, the rule, the task, the
    input, `--resume`); the model's invalid `result.json` after `--resume` is `FAIL_FATAL`;
    `--check` leaves it to the model; the `agent` instance's `subagent` level is the subagent's name."""
    problems = []
    root, _ = _project(ctx)
    _instance(root, "05-nblm", "mcp", run=[("validate_scan", 30)],
              settings={"server": "notebooklm", "tool": "ask_question", "check_tool": "get_health",
                        "instructions": "instructions.md"})
    (root / ".alespec-plugins/instance/05-nblm/instructions.md").write_text("# task\n", encoding="utf-8")
    r = _pr(ctx, root, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 3, "HÍVÁS KELL", "mcp/mcp.md", ".alespec-plugins/instance/05-nblm/instructions.md", "input.json", "--resume",
           problems=problems, label="call")
    out = root / ROUND / "plugins/validate_scan/05-nblm"
    try:
        inp = json.loads((out / "input.json").read_text(encoding="utf-8"))
        if inp.get("action") != "run" or (inp.get("point") or {}).get("name") != "validate_scan":
            problems.append(f"the input.json is faulty: {inp}")
    except (OSError, ValueError) as e:
        problems.append(f"no input.json: {e}")
    (out / "result.json").write_text(json.dumps({"contract": 1, "status": "PASS", "message": "no violation",
                                                 "items": [{"id": "nblm-x", "text": "y"}]}), encoding="utf-8")
    r = _pr(ctx, root, "--point", "validate_scan", "--round-dir", ROUND, "--resume")
    expect(r, 2, "05-nblm (mcp, mcp): FAIL_FATAL", problems=problems, label="invalid response")
    r = _pr(ctx, root, "--check", "05-nblm")
    expect(r, 0, "mcp/mcp.md", problems=problems, label="check is the model's")
    root2, _ = _project(ctx, "proj2")
    _instance(root2, "05-kb", "mcp", run=[("validate_scan", 30)],
              settings={"server": "atlassian", "tools": ["searchConfluence", "getConfluenceContent"], "max_calls": 5,
                        "instructions": "instructions.md"})
    (root2 / ".alespec-plugins/instance/05-kb/instructions.md").write_text("# task\n", encoding="utf-8")
    r = _pr(ctx, root2, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 3, "HÍVÁS KELL", "mcp/mcp.md", ".alespec-plugins/instance/05-kb/instructions.md", "--resume",
           problems=problems, label="call, instance with `tools`")
    out2 = root2 / ROUND / "plugins/validate_scan/05-kb"
    (out2 / "result.json").write_text(json.dumps({"contract": 1, "status": "PASS", "message": "read 2 pages"}),
                                      encoding="utf-8")
    r = _pr(ctx, root2, "--point", "validate_scan", "--round-dir", ROUND, "--resume")
    expect(r, 2, "05-kb (mcp, mcp): FAIL_FATAL", "nyers válasza sincs", problems=problems,
           label="PASS without a raw MCP response")
    root3, _ = _project(ctx, "proj3")
    _instance(root3, "07-kb", "knowledge-base", run=[("validate_scan", 40)],
              settings={"server": "atlassian", "tools": ["searchConfluence", "getConfluenceContent"], "skip_in_ci": True})
    r = _pr(ctx, root3, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 3, "HÍVÁS KELL", "knowledge-base/mcp.md", "--resume", problems=problems,
           label="knowledge-base call (without instructions.md)")
    out3 = root3 / ROUND / "plugins/validate_scan/07-kb"
    (out3 / "mcp-reply-1.md").write_text("# 01-coding-standards\n[… omitted: sections 3-5]\n", encoding="utf-8")
    (out3 / "result.json").write_text(json.dumps({"contract": 1, "status": "PASS", "message": "1 page, no violation",
                                                  "reports": ["mcp-reply-1.md"]}), encoding="utf-8")
    r = _pr(ctx, root3, "--point", "validate_scan", "--round-dir", ROUND, "--resume")
    expect(r, 0, "07-kb (knowledge-base, mcp): PASS", problems=problems, label="knowledge-base PASS with a raw response")
    root4, _ = _project(ctx, "proj4")
    _instance(root4, "07-kb", "knowledge-base", run=[("validate_scan", 40)],
              settings={"server": "atlassian", "tools": ["search"], "skip_in_ci": True})
    r = _pr(ctx, root4, "--point", "validate_scan", "--round-dir", ROUND, env={"CI": "true"})
    expect(r, 0, "07-kb (knowledge-base, mcp): SKIPPED — skip_in_ci", problems=problems, label="knowledge-base CI")
    _instance(root, "06-acc", "agent", run=[("after_validate", 10)], settings={"subagent": "medium"})
    (root / ".alespec-plugins/instance/06-acc/instructions.md").write_text("# task\n", encoding="utf-8")
    r = _pr(ctx, root, "--point", "after_validate", "--round-dir", ROUND)
    expect(r, 3, "as-plugin-agent-medium", "agent/agent.md", problems=problems, label="agent call")
    return done(ctx, problems)



def _setup_schema(ctx):
    """The `setup.json` of the 14 factory codes passes `plugin_loader.py validate` (`exit 0`), and there is no
    `setup_plugin.md` under `prompts/plugins/`; an old-form code (`setup_plugin.md`, without a schema) is `exit 2` with the
    action (`install-plugin.sh <code> --path`); a faulty schema, a missing language text and a stray file in the language
    folder are `exit 2` naming the error."""
    import shutil
    problems = []
    codes = sorted(p.parent for p in PLUGINS.glob("*/plugin.json"))
    if len(codes) != 14:
        problems.append(f"{len(codes)} factory codes, not 14")
    for d in codes:
        r = _run(ctx, ctx.workdir, PLUGINS, "validate", str(d), script="plugin_loader.py")
        expect(r, 0, f"`{d.name}`", problems=problems, label=f"validate {d.name}")
    if list(PLUGINS.glob("*/setup_plugin.md")):
        problems.append("`setup_plugin.md` remained under `prompts/plugins/`")

    def broken(name, mutate):
        d = ctx.workdir / name / "command"
        shutil.copytree(PLUGINS / "command", d, ignore=shutil.ignore_patterns("__pycache__"))
        mutate(d)
        return _run(ctx, ctx.workdir, d.parent, "validate", str(d), script="plugin_loader.py")

    def old_form(d):
        (d / "setup.json").unlink()
        shutil.rmtree(d / "lang")
        (d / "setup_plugin.md").write_text("# command — setup interview\n", encoding="utf-8")
    r = broken("old", old_form)
    expect(r, 2, "setup_plugin.md", "install-plugin.sh command --path", problems=problems, label="old form")

    def bad_key(d):
        data = json.loads((d / "setup.json").read_text(encoding="utf-8"))
        data["questions"].append({"id": "nincs_ilyen", "type": "string"})
        (d / "setup.json").write_text(json.dumps(data), encoding="utf-8")
    r = broken("badkey", bad_key)
    expect(r, 2, "nincs_ilyen", problems=problems, label="unknown setting key")

    def no_text(d):
        (d / "lang" / "hu" / "setup.json").unlink()
    r = broken("notext", no_text)
    expect(r, 2, "lang/hu/setup.json", problems=problems, label="missing Hungarian text")

    def missing_label(d):
        path = d / "lang" / "en" / "setup.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        del data["questions"]["cmd"]
        path.write_text(json.dumps(data), encoding="utf-8")
    r = broken("nolabel", missing_label)
    expect(r, 2, "cmd", problems=problems, label="missing question text")

    def stray(d):
        (d / "lang" / "hu" / "notes.md").write_text("x\n", encoding="utf-8")
    r = broken("stray", stray)
    expect(r, 2, "notes.md", problems=problems, label="stray file in the language folder")

    # `normalize` and `detect` are the plugin's own, declared rules: a well-formed one passes, with the old name
    # (the rule wired into the framework) or a faulty pattern `exit 2`; `require` needs the plugin's own `invalid_url`
    # text (in both languages, with `{value}`)
    def rule(**fields):
        def mutate(d):
            data = json.loads((d / "setup.json").read_text(encoding="utf-8"))
            q = next(x for x in data["questions"] if x["id"] == "cmd")
            q.update(fields)
            (d / "setup.json").write_text(json.dumps(data), encoding="utf-8")
        return mutate
    for label, fields, code, needle in (
            ("normalize: hostname", {"normalize": {"keep": "hostname", "extract": {"cwd": "[?&]dir=([^&]+)"}}}, 0, ""),
            ("normalize: old name", {"normalize": "jira-root"}, 2, "normalize"),
            ("normalize: not fitting the type", {"normalize": {"keep": "origin"}}, 2, "normalize"),
            ("normalize: into a nonexistent question", {"normalize": {"keep": "hostname", "extract": {"nincs": "@port"}}}, 2,
             "normalize.extract.nincs"),
            ("normalize: require without text", {"normalize": {"keep": "hostname", "require": "^https://"}}, 2,
             "invalid_url"),
            ("detect: rule list", {"detect": [{"file": ["pom.xml", "build.gradle"], "value": "mvn test"},
                                                 {"file": "Makefile", "pattern": "^test:\\s*(\\S+)"}]}, 0, ""),
            ("detect: old name", {"detect": "sonar_scanner"}, 2, "detect"),
            ("detect: a file outside the project", {"detect": [{"file": "../x", "value": "a"}]}, 2, "detect")):
        r = broken("rule-" + str(abs(hash(label))), rule(**fields))
        expect(r, code, *([needle] if needle else []), problems=problems, label=label)
    return done(ctx, problems)

CASES = [
    ("plugin-loader/setup-schema", _setup_schema),
    ("factory-plugins/command-two-instances", _command_two_instances),
    ("factory-plugins/semgrep-sarif", _semgrep),
    ("factory-plugins/shape-and-text", _shape),
    ("factory-plugins/mcp-agent-call", _mcp_resume),
]
