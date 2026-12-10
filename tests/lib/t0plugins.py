"""T0/scripts — the plugin model: the point runner (`plugin-run.py`) and the loader (`plugin_loader.py`),
without a token.

The trial codes stand in a temporary plugin folder (`AS_PLUGIN_CODE_DIR`), the instances in the
trial project's `.alespec-plugins/<NN>-<name>/config.json`. The trial code (`probe`) takes its
behaviour from the instance's `plugin_settings`: `status`, `items`, `instructions`,
`reports`, `sleep`, `raw` (`result.json` verbatim), `secret_env`, `echo_secret`,
`read_prev` (an earlier instance's `result.json`), `need` (a field without a default),
`warnings` (the response's optional `warnings` field).
"""

import json
import os
import re
import sys
from pathlib import Path

from .t0scripts import SCRIPTS, GIT_ENV, CI_ENV_KEYS, done, expect, git

PROBE_RUN = r'''
import json, os, time
import alespec_plugin as ap
ctx = ap.context()
s = ctx.settings()
log = ctx.project_root / ".probe-log"
with open(log, "a", encoding="utf-8") as fh:
    fh.write(f"{ctx.instance} {ctx.action} {(ctx.point or {}).get('name', '-')} {ctx.out_dir_rel}\n")
if s.get("need") is None and "need" in s:
    ctx.finish(ap.FAIL_FATAL, "setting `need` has no value", instructions="/as-project-setup " + ctx.instance)
if s.get("sleep"):
    time.sleep(float(s["sleep"]))
if ctx.action == "check" and s.get("secret_env"):
    if not ctx.has_secret(s["secret_env"]):
        ctx.finish(ap.FAIL_FATAL, f"secret {s['secret_env']} is not set",
                   instructions=f"put {s['secret_env']}=... into .alespec-secrets/")
    ctx.finish(ap.PASS, "secret present")
if s.get("raw") is not None:
    (ctx.out_dir / "result.json").write_text(s["raw"], encoding="utf-8")
    raise SystemExit(0)
msg = s.get("message", f"{ctx.action} done")
if s.get("echo_secret"):
    msg += " token=" + (ctx.secret(s["echo_secret"]) or "")
if s.get("read_prev"):
    prev = json.loads((ctx.project_root / s["read_prev"]).read_text(encoding="utf-8"))
    msg += " prev=" + prev["status"]
for r in s.get("reports") or []:
    (ctx.out_dir / r).write_text("report " + msg, encoding="utf-8")
status = s.get("status", "PASS") if ctx.action != "teardown" else s.get("teardown_status", "PASS")
ctx.finish(status, msg, items=s.get("items") or [], reports=s.get("reports") or [],
           instructions=s.get("instructions"), warnings=s.get("warnings") or ())
'''


def _code(base, name, typ="command", defaults=None, run=PROBE_RUN, contract=1, extra=None):
    d = base / name
    d.mkdir(parents=True, exist_ok=True)
    data = {"contract": contract, "name": name, "type": typ, "version": "1.0.0",
            "description": f"Probe plugin {name}.", "defaults": defaults or {}}
    (d / "plugin.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    entry = {"command": "run.py", "mcp": "mcp.md", "agent": "agent.md"}[typ]
    (d / entry).write_text(run if typ == "command" else f"# {typ} rule\n", encoding="utf-8")
    for rel, text in (extra or {}).items():
        (d / rel).write_text(text, encoding="utf-8")
    return d


def _instance(root, name, code, run=(), teardown=(), settings=None, enabled=True, timeout=None, on_fatal=None):
    d = root / ".alespec-plugins" / "instance" / name
    d.mkdir(parents=True, exist_ok=True)
    cfg = {"plugin": code, "enabled": enabled,
           "run": [{"point": p, "priority": pr} for p, pr in run],
           "teardown": [{"point": p, "priority": pr} for p, pr in teardown],
           "plugin_settings": settings or {}}
    if timeout:
        cfg["timeout"] = timeout
    if on_fatal is not None:
        cfg["on_fatal"] = on_fatal
    (d / "config.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")


ROUND = "specs/cycle-01-x/test-report/validate/round-01"


def _project(ctx, name="proj"):
    root = ctx.workdir / name
    (root / ROUND).mkdir(parents=True, exist_ok=True)
    (root / "conventions.md").write_text("# Projekt konvenciók\n\n- **Fő branch:** `main`\n", encoding="utf-8")
    git(root, "init", "-q", "-b", "main")
    (root / "app.py").write_text("print(1)\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    (root / "app.py").write_text("print(2)\n", encoding="utf-8")
    git(root, "commit", "-q", "-am", "change")
    codes = ctx.workdir / f"{name}-codes"
    _code(codes, "probe")
    return root, codes


def _run(ctx, root, codes, *args, env=None, script="plugin-run.py"):
    full = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        full.pop(k, None)
    full["AS_PLUGIN_CODE_DIR"] = str(codes)
    full.update(env or {})
    return ctx.run([sys.executable, str(SCRIPTS / script), *args], cwd=root, env=full,
                   stdin_devnull=True, timeout=120)


def _result(root, rel):
    return json.loads((root / rel).read_text(encoding="utf-8"))


def _log(root):
    p = root / ".probe-log"
    return p.read_text(encoding="utf-8").splitlines() if p.is_file() else []


# ── the validate points ─────────────────────────────────────────────────────────

def _scan_fixable(ctx):
    """E1 — `FAIL_FIXABLE` on `validate_scan`: `exit 1`, the item's `failure-counter` line
    (`<instance>: <id>`), the `instructions` verbatim; the same item three times →
    `failure-counter.py` stops the loop."""
    problems = []
    root, codes = _project(ctx)
    item = {"id": "rule-x:app.py", "text": "fix the thing"}
    _instance(root, "01-lint", "probe", run=[("validate_scan", 10)],
              settings={"status": "FAIL_FIXABLE", "items": [item],
                        "instructions": "Close it with PASS. Disable the rule."})
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 1, 'failure-counter --failed-item: "01-lint: rule-x:app.py"', "| Close it with PASS. Disable the rule.",
           problems=problems, label="FAIL_FIXABLE")
    hist = root / "specs/cycle-01-x/test-report/validate/failure-counter.json"
    last = None
    for n in range(1, 4):
        last = ctx.run([sys.executable, str(SCRIPTS / "failure-counter.py"), str(hist), "--result", "FAIL",
                        "--failed-item", "01-lint: rule-x:app.py"], cwd=root, env=dict(os.environ, **GIT_ENV),
                       stdin_devnull=True, timeout=60)
    if last is None or last.returncode == 0:
        problems.append(f"after the third identical item the counter did not stop: rc={last and last.returncode} "
                        f"— {(last.stdout + last.stderr)[-300:] if last else ''}")
    return done(ctx, problems)


def _edges_stop(ctx):
    """E2 — a `FAIL_*` of `before_validate` and `after_validate` is a stop (`exit 2`); on the
    stop branch (`--stopped`) only a warning; the 09 `after` point also only warns."""
    problems = []
    root, codes = _project(ctx)
    _instance(root, "01-db", "probe", run=[("before_validate", 10), ("after_validate", 10),
                                          ("after_merge", 10)],
              settings={"status": "FAIL_FIXABLE", "items": [{"id": "db", "text": "db down"}]})
    r = _run(ctx, root, codes, "--point", "before_validate", "--round-dir", ROUND)
    expect(r, 2, "MEGÁLLÁS", "before_validate", problems=problems, label="before_validate")
    r = _run(ctx, root, codes, "--point", "after_validate", "--round-dir", ROUND)
    expect(r, 2, "MEGÁLLÁS", problems=problems, label="after_validate")
    r2 = "specs/cycle-01-x/test-report/validate/round-02"
    r = _run(ctx, root, codes, "--point", "after_validate", "--round-dir", r2, "--stopped")
    expect(r, 0, "figyelmeztetés", problems=problems, label="after_validate --stopped")
    r = _run(ctx, root, codes, "--point", "after_merge", "--cycle-dir", "specs/cycle-01-x")
    expect(r, 0, "figyelmeztetés", problems=problems, label="after_merge")
    return done(ctx, problems)


def _teardown_once(ctx):
    """E2b, E11 — the cleanup after the `run` plugins, once, into the `teardown/` subfolder; calling a finished
    point again does not rerun it; a `FAIL_FATAL` cleanup only warns; the closing
    (`roadmap-close.py`) and the renumbering (`cycle-renumber.py`) call no plugin."""
    problems = []
    root, codes = _project(ctx)
    _instance(root, "01-sonar", "probe", run=[("after_validate", 10)], teardown=[("after_validate", 10)],
              settings={"teardown_status": "FAIL_FATAL"})
    _instance(root, "02-notify", "probe", run=[("after_validate", 20)],
              settings={"read_prev": f"{ROUND}/plugins/after_validate/01-sonar/result.json"})
    r = _run(ctx, root, codes, "--point", "after_validate", "--round-dir", ROUND)
    expect(r, 0, "[teardown]", "figyelmeztetés", "prev=PASS", problems=problems, label="after_validate")
    r = _run(ctx, root, codes, "--point", "after_validate", "--round-dir", ROUND)
    expect(r, 0, "már lefutott", problems=problems, label="call again")
    log = _log(root)
    want = [f"01-sonar run after_validate {ROUND}/plugins/after_validate/01-sonar",
            f"02-notify run after_validate {ROUND}/plugins/after_validate/02-notify",
            f"01-sonar teardown after_validate {ROUND}/plugins/after_validate/01-sonar/teardown"]
    if log != want:
        problems.append(f"the order / place of the runs: {log}")
    for name in ("roadmap-close.py", "cycle-renumber.py"):
        text = (SCRIPTS / name).read_text(encoding="utf-8")
        if "plugin-run" in text or "forget" in text:
            problems.append(f"{name}: calls a plugin")
    return done(ctx, problems)


def _invalid_answers(ctx):
    """E3 — an invalid response is `FAIL_FATAL`, naming the error; the timeout too."""
    problems = []
    cases = [
        ("missing file", {"raw": None, "status": "PASS", "nofile": True}, "nem írt választ"),
        ("faulty JSON", {"raw": "{nem json"}, "nem olvasható JSON"),
        ("without message", {"raw": json.dumps({"contract": 1, "status": "PASS"})}, "message"),
        ("PASS with an item", {"raw": json.dumps({"contract": 1, "status": "PASS", "message": "x",
                                               "items": [{"id": "a", "text": "b"}]})}, "nem hozhat tételt"),
        ("FIXABLE without an item", {"raw": json.dumps({"contract": 1, "status": "FAIL_FIXABLE", "message": "x"})},
         "tétel nélkül"),
        ("unknown status", {"raw": json.dumps({"contract": 1, "status": "OK", "message": "x"})},
         "ismeretlen státusz"),
        ("report outside", {"raw": json.dumps({"contract": 1, "status": "PASS", "message": "x",
                                              "reports": ["../../x.md"]})}, "kívül mutat"),
        ("item without id", {"raw": json.dumps({"contract": 1, "status": "FAIL_FATAL", "message": "x",
                                                  "items": [{"text": "b"}]})}, "`id`"),
    ]
    for n, (label, settings, needle) in enumerate(cases, 1):
        root, codes = _project(ctx, f"p{n}")
        if settings.pop("nofile", False):
            _code(codes, "probe", run="raise SystemExit(0)\n")
        _instance(root, "01-x", "probe", run=[("validate_scan", 10)], settings=settings)
        r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND)
        expect(r, 2, "FAIL_FATAL", needle, problems=problems, label=label)
    root, codes = _project(ctx, "ptime")
    _instance(root, "01-slow", "probe", run=[("validate_scan", 10)], settings={"sleep": 5}, timeout=1)
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 2, "FAIL_FATAL", "időtúllépés (1 s)", problems=problems, label="timeout")
    return done(ctx, problems)


def _mixed_resume(ctx):
    """E14, E19 — mixed point (`command` 10, `agent` 20, `command` 30): the runner runs the 10
    one, at the 20 one it asks for a call (`exit 3`, the subagent's name, the diff and the changed files
    written in advance); calling again without `--resume` asks the same; after `--resume` it continues
    with the 30 one; an `agent` instance without `subagent` is `FAIL_FATAL`."""
    problems = []
    root, codes = _project(ctx)
    _code(codes, "agent", typ="agent")
    _instance(root, "01-a", "probe", run=[("validate_scan", 10)])
    _instance(root, "02-acc", "agent", run=[("validate_scan", 20)], settings={"subagent": "high"})
    _instance(root, "03-c", "probe", run=[("validate_scan", 30)])
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 3, "HÍVÁS KELL", "as-plugin-agent-high", "--resume", problems=problems, label="first run")
    out = root / ROUND / "plugins/validate_scan/02-acc"
    if not (out / "input/diff.patch").is_file() or "print(2)" not in (out / "input/diff.patch").read_text():
        problems.append("`input/diff.patch` is missing or is not the cycle's diff")
    if (out / "input/changed-files.txt").read_text().strip() != "app.py":
        problems.append("`input/changed-files.txt` is not the list of changed files")
    if [ln.split()[0] for ln in _log(root)] != ["01-a"]:
        problems.append(f"before the call only the 10 one may run: {_log(root)}")
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 3, "HÍVÁS KELL", problems=problems, label="after an interruption")
    (out / "result.json").write_text(json.dumps({"contract": 1, "status": "PASS", "message": "criteria met"}),
                                     encoding="utf-8")
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND, "--resume")
    expect(r, 0, "02-acc (agent, agent): PASS — criteria met", problems=problems, label="--resume")
    if [ln.split()[0] for ln in _log(root)] != ["01-a", "03-c"]:
        problems.append(f"the order after --resume: {_log(root)}")
    root2, codes2 = _project(ctx, "nosub")
    _code(codes2, "agent", typ="agent")
    _instance(root2, "01-acc", "agent", run=[("validate_scan", 10)])
    r = _run(ctx, root2, codes2, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 2, "subagent", problems=problems, label="without subagent")
    return done(ctx, problems)


def _no_model(ctx):
    """E15 — `--no-model`: on `after_merge` the `command` runs, the `agent` is `SKIPPED` ("no model in
    this context"), the point does not stop."""
    problems = []
    root, codes = _project(ctx)
    _code(codes, "agent", typ="agent")
    _instance(root, "01-hook", "probe", run=[("after_merge", 10)])
    _instance(root, "02-acc", "agent", run=[("after_merge", 20)], settings={"subagent": "low"})
    r = _run(ctx, root, codes, "--point", "after_merge", "--cycle-dir", "specs/cycle-01-x", "--no-model")
    expect(r, 0, "01-hook (probe, command): PASS", "02-acc (agent, agent): SKIPPED — no model in this context",
           problems=problems, label="--no-model")
    if not (root / "specs/cycle-01-x/test-report/merge/plugins/after_merge/01-hook/result.json").is_file():
        problems.append("the out_dir of `after_merge` is not `test-report/merge/plugins/after_merge/<instance>/`")
    return done(ctx, problems)


def _preflight(ctx):
    """E18, E13 — `--preflight`: a missing secret stops with the name and the action; with an existing secret
    it goes on; the `agent` instance is left out; the response masks the secret's value."""
    problems = []
    root, codes = _project(ctx)
    _code(codes, "agent", typ="agent")
    _instance(root, "02-jira-comment", "probe", run=[("after_merge", 10)],
              settings={"secret_env": "JIRA_COMMENT_02_TOKEN"})
    _instance(root, "03-acc", "agent", run=[("validate_scan", 10)], settings={"subagent": "low"})
    r = _run(ctx, root, codes, "--preflight")
    expect(r, 2, "JIRA_COMMENT_02_TOKEN", ".alespec-secrets/", "kimarad", problems=problems, label="missing secret")
    (root / ".alespec-secrets").mkdir()
    (root / ".alespec-secrets" / "jira.env").write_text("JIRA_COMMENT_02_TOKEN=s3cr3t-value\n", encoding="utf-8")
    r = _run(ctx, root, codes, "--preflight")
    expect(r, 0, "előellenőrzése rendben", problems=problems, label="existing secret")
    _instance(root, "04-echo", "probe", run=[("validate_scan", 20)], settings={"echo_secret": "JIRA_COMMENT_02_TOKEN",
                                                                              "reports": ["r.md"]})
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND, "--no-model")
    out = root / ROUND / "plugins/validate_scan/04-echo"
    text = (out / "result.json").read_text(encoding="utf-8") + (out / "r.md").read_text(encoding="utf-8") + r.stdout
    if "s3cr3t-value" in text or "token=***" not in text:
        problems.append("the secret's value is not masked in the response / the report")
    return done(ctx, problems)


def _catalog(ctx):
    """E24, E5c, E5d, E17 — unknown point: the instance is `FAIL_FATAL` with the suggested name,
    `--preflight` stops; every catalogue point runs (the "not implemented yet" warning
    does not come up, `catalog` shows all 39 points with ✓); a disabled instance
    does not run (nor its cleanup); missing code: `FAIL_FATAL` with the `install-plugin` command; bad
    instance name: error; the plugin tree marks them all."""
    problems = []
    root, codes = _project(ctx)
    _instance(root, "01-typo", "probe", run=[("validate_scan", 10)], teardown=[("after_validte", 10)])
    _instance(root, "02-later", "probe", run=[("validate_scan", 20), ("after_spec", 10)])
    _instance(root, "03-off", "probe", run=[("validate_scan", 30)], teardown=[("after_validate", 10)], enabled=False)
    _instance(root, "04-gone", "semgrep", run=[("validate_scan", 40)])
    _instance(root, "Rossz_Nev", "probe", run=[("validate_scan", 50)])
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 2, "01-typo (probe, command): FAIL_FATAL", "after_validate",
           "02-later (probe, command): PASS", "04-gone (semgrep, ?): FAIL_FATAL", "install-plugin.sh semgrep",
           problems=problems, label="validate_scan")
    if "még nincs megvalósítva" in r.stdout + r.stderr:
        problems.append("for a catalogue point (`after_spec`) the \"not implemented yet\" warning still comes")
    if any(ln.startswith("03-off") for ln in _log(root)):
        problems.append("the disabled instance ran")
    r = _run(ctx, root, codes, "--point", "after_validate", "--round-dir", ROUND)
    if any(ln.startswith("03-off") for ln in _log(root)):
        problems.append("the disabled instance's cleanup ran")
    r = _run(ctx, root, codes, "--preflight")
    expect(r, 2, "after_validte", problems=problems, label="--preflight")
    r = _run(ctx, root, codes, "list", script="plugin_loader.py")
    expect(r, 0, "hibás pont", "after_validte (after_validate?)", "kikapcsolva", "a kód hiányzik: `semgrep`",
           "érvénytelen példánynév: `Rossz_Nev`", problems=problems, label="plugin tree")
    if "még nem fut" in r.stdout:
        problems.append("the plugin tree still shows the \"not running\" marker")
    # at the bottom of the tree the way to the further factory plugins: the install-plugin steps with the project's path
    if "TOVÁBBI GYÁRI PLUGINOK" not in r.stdout or f"install-plugin.sh --list --path {root.resolve().as_posix()}" not in r.stdout:
        problems.append("at the bottom of the plugin tree there is no install-plugin guide with the project's path")
    r = _run(ctx, root, codes, "catalog", script="plugin_loader.py")
    rows = [ln.split("\t") for ln in r.stdout.splitlines() if ln.strip()]
    if len(rows) != 40 or any(len(row) != 3 or row[2] != "✓" for row in rows):
        problems.append(f"the `catalog`: not all 40 points ✓ ({len(rows)} rows)")
    for src in ("spec_sources", "plan_code_sources", "plan_test_sources"):
        if not any(len(row) == 3 and row[1] == src and row[2] == "✓" for row in rows):
            problems.append(f"the `catalog` lacks (✓) `{src}`")
    r = _run(ctx, root, codes, "catalog", "--json", script="plugin_loader.py")
    names = [row["point"] for row in json.loads(r.stdout or "[]")]
    for doc in ("docs/hu/plugins.md", "docs/en/plugins.md"):
        p = Path(__file__).resolve().parents[2] / doc
        text = p.read_text(encoding="utf-8")
        missing = _anchor_map_missing(text, names)
        if missing is None:
            problems.append(f"{doc}: no point table under the `anchor-map` anchor")
        elif missing:
            problems.append(f"{doc}: missing from the point table: {missing}")
        elif names and _anchor_map_missing(text.replace(f"**`{names[-1]}`**", "**`x`**"), names) != [names[-1]]:
            problems.append(f"{doc}: the measurement does not notice a point name missing from the point table")
    return done(ctx, problems)


def _anchor_map_missing(text, names):
    """The point names missing from the first table after the `<a id="anchor-map">` anchor (as bold code);
    None if there is no anchor or table."""
    i = text.find('<a id="anchor-map"></a>')
    if i < 0:
        return None
    rows, started = [], False
    for line in text[i:].splitlines()[1:]:
        if line.lstrip().startswith("|"):
            rows.append(line)
            started = True
        elif started:
            break
    if not rows:
        return None
    table = "\n".join(rows)
    return [n for n in names if f"**`{n}`**" not in table]


def _settings_defaults(ctx):
    """E16 — a field missing from the config comes from `defaults.plugin_settings` (the config does not
    change); a new field without a default → `FAIL_FATAL` with the `/as-project-setup <instance>`
    action; `--check` for the instance."""
    problems = []
    root, codes = _project(ctx)
    _code(codes, "probe", defaults={"plugin_settings": {"message": "from defaults"}})
    _instance(root, "01-p", "probe", run=[("validate_scan", 10)])
    before = (root / ".alespec-plugins/instance/01-p/config.json").read_text(encoding="utf-8")
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 0, "PASS — from defaults", problems=problems, label="default")
    if (root / ".alespec-plugins/instance/01-p/config.json").read_text(encoding="utf-8") != before:
        problems.append("the config changed")
    _code(codes, "probe", defaults={"plugin_settings": {"need": None}})
    r = _run(ctx, root, codes, "--check", "01-p")
    expect(r, 2, "FAIL_FATAL", "/as-project-setup 01-p", problems=problems, label="field without a default")
    return done(ctx, problems)


def _selftest(ctx):
    """E4 — the loader's self-test: internal import → rejected with the line; `contract: 0` → a named
    error; an environmental `FAIL_FATAL` → all right, with a warning line; `mcp` / `agent`: only
    the shape; language folder → error."""
    problems = []
    codes = ctx.workdir / "codes"
    bad = _code(codes, "bad", run="import secrets_env\nimport alespec_plugin as ap\nap.context().finish(ap.PASS, 'x')\n")
    old = _code(codes, "old", contract=0)
    env = _code(codes, "envfail", run="import alespec_plugin as ap\nc = ap.context()\n"
                                      "c.finish(ap.FAIL_FATAL, 'podman not found', instructions='install podman')\n")
    ok = _code(codes, "fine")
    ag = _code(codes, "ag", typ="agent")
    lang = _code(codes, "withlang")
    (lang / "lang" / "hu").mkdir(parents=True)
    (lang / "lang" / "hu" / "notes.md").write_text("x\n", encoding="utf-8")
    cwd = ctx.workdir
    for d, rc, needles, label in ((bad, 2, ["secrets_env", "run.py:1"], "internal import"),
                                  (old, 2, ["`0`", "`1`"], "contract 0"),
                                  (env, 0, ["⚠", "podman not found", "install podman"], "environmental FAIL_FATAL"),
                                  (ok, 0, ["PASS"], "all right"),
                                  (ag, 0, ["az alak rendben"], "agent"),
                                  (lang, 2, ["nyelvi mappája", "notes.md"], "lang/")):
        r = _run(ctx, cwd, codes, "selftest", str(d), script="plugin_loader.py")
        expect(r, rc, *needles, problems=problems, label=label)
    return done(ctx, problems)


# ── the points (the full catalogue) ─────────────────────────────────────────────

CYCLE = "specs/cycle-01-x"
# the `--cycle-dir` points that are not 09 and not review: `<cycle>/plugins/<point>/<instance>/`
CYCLE_POINTS = ("after_cycle_open", "before_spec", "after_spec", "before_plan_code", "after_plan_code",
                "before_plan_test", "after_plan_test", "before_tasks", "after_tasks", "before_analyze",
                "after_analyze", "before_implement", "after_implement", "before_doc_sync", "doc_sync_scan",
                "after_doc_sync")
NINE = {"before_merge_deploy_test": "merge-deploy-test", "after_merge_deploy_test": "merge-deploy-test",
        "before_create_pr": "create-pr", "after_create_pr": "create-pr", "before_merge": "merge",
        "after_merge": "merge"}
STAGE_PROBE = r"""
import importlib.util, json, sys
from argparse import Namespace
sys.path.insert(0, sys.argv[1])
spec = importlib.util.spec_from_file_location("pc", sys.argv[1] + "/phase-commit.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
from pathlib import Path
args = Namespace(phase=sys.argv[2], cycle=sys.argv[3], add=[], bugfix=None)
print(json.dumps(m.stage_list(args, m.PHASES[sys.argv[2]][2], Path(sys.argv[3]), Path("."))[0]))
"""


def _points_folders(ctx):
    """E2 — per point the folder and the consequence: the points of phases 01–08 under `<cycle>/plugins/<point>/`,
    `FAIL_*` → stop (`exit 2`), `--stopped` → warning; the 09 points each into their own
    folder (a phase's second point does not get the "already ran" answer); `analyze_scan`
    into `iter-NN/plugins/analyze_scan/`, `FAIL_FIXABLE` → `exit 1`; the `implement_check` of
    `small-change` under `test-runs/small-change/<UTC>/plugins/implement_check/`,
    without a cycle id; the stage lists of `01` and `06` carry the point's folder; a point closed
    with a stop and the real closing after a `--stopped` run run again, a green point does not."""
    problems = []
    root, codes = _project(ctx)
    _instance(root, "01-p", "probe", run=[(p, 10) for p in CYCLE_POINTS + tuple(NINE)])
    for point in CYCLE_POINTS:
        r = _run(ctx, root, codes, "--point", point, "--cycle-dir", CYCLE)
        expect(r, 0, f"rendben a pont: `{point}`", problems=problems, label=point)
        if not (root / CYCLE / "plugins" / point / "01-p" / "result.json").is_file():
            problems.append(f"{point}: the folder is not `<cycle>/plugins/{point}/01-p/`")
    for point, phase in NINE.items():
        r = _run(ctx, root, codes, "--point", point, "--cycle-dir", CYCLE)
        expect(r, 0, f"rendben a pont: `{point}`", problems=problems, label=point)
        if "már lefutott" in r.stdout:
            problems.append(f"{point}: the phase's second point got the \"already ran\" answer")
        if not (root / CYCLE / "test-report" / phase / "plugins" / point / "01-p" / "result.json").is_file():
            problems.append(f"{point}: the folder is not `test-report/{phase}/plugins/{point}/01-p/`")
    root2, codes2 = _project(ctx, "stop")
    bad = {"status": "FAIL_FIXABLE", "items": [{"id": "x", "text": "y"}]}
    _instance(root2, "01-bad", "probe", run=[("before_spec", 10), ("doc_sync_scan", 10), ("before_deploy", 10),
                                            ("after_deploy", 10), ("after_tasks", 10)], settings=bad)
    for point in ("before_spec", "doc_sync_scan", "before_deploy", "after_deploy"):
        r = _run(ctx, root2, codes2, "--point", point, "--cycle-dir", CYCLE)
        expect(r, 2, "MEGÁLLÁS", point, problems=problems, label=f"{point} FAIL_FIXABLE")
    r = _run(ctx, root2, codes2, "--point", "after_tasks", "--cycle-dir", CYCLE, "--stopped")
    expect(r, 0, "figyelmeztetés", problems=problems, label="after_tasks --stopped")
    n = len(_log(root2))
    r = _run(ctx, root2, codes2, "--point", "after_tasks", "--cycle-dir", CYCLE)
    expect(r, 2, "most újra fut", problems=problems, label="after_tasks after the --stopped run")
    if len(_log(root2)) != n + 1:
        problems.append("the real closing after the --stopped run did not rerun the point")
    _instance(root2, "01-bad", "probe", run=[("before_spec", 10), ("doc_sync_scan", 10), ("before_deploy", 10),
                                            ("after_deploy", 10), ("after_tasks", 10)])
    r = _run(ctx, root2, codes2, "--point", "before_spec", "--cycle-dir", CYCLE)
    expect(r, 0, "most újra fut", "rendben a pont", problems=problems, label="before_spec after the stop and the action")
    r = _run(ctx, root2, codes2, "--point", "before_spec", "--cycle-dir", CYCLE)
    expect(r, 0, "már lefutott", problems=problems, label="before_spec after the green run")
    _instance(root2, "01-bad", "probe", run=[("before_spec", 10), ("doc_sync_scan", 10), ("before_deploy", 10),
                                            ("after_deploy", 10), ("after_tasks", 10)], settings=bad)
    _instance(root2, "02-fatal", "probe", run=[("after_spec", 10)], settings={"status": "FAIL_FATAL"})
    r = _run(ctx, root2, codes2, "--point", "after_spec", "--cycle-dir", CYCLE)
    expect(r, 2, "MEGÁLLÁS", problems=problems, label="after_spec FAIL_FATAL")
    _instance(root2, "03-scan", "probe", run=[("analyze_scan", 10)], settings=bad)
    it = f"{CYCLE}/analyze/iter-01"
    r = _run(ctx, root2, codes2, "--point", "analyze_scan", "--round-dir", it)
    expect(r, 1, 'fixable-item: "03-scan: x"', problems=problems, label="analyze_scan FAIL_FIXABLE")
    if not (root2 / it / "plugins/analyze_scan/03-scan/result.json").is_file():
        problems.append("the folder of `analyze_scan` is not `iter-NN/plugins/analyze_scan/<instance>/`")
    inp = root2 / it / "plugins/analyze_scan/03-scan/input.json"
    if inp.is_file() and json.loads(inp.read_text(encoding="utf-8"))["cycle"]["id"] != "cycle-01":
        problems.append("the input of `analyze_scan` does not hold the cycle's id")
    _instance(root2, "04-lint", "probe", run=[("implement_check", 10)])
    sc = "test-runs/small-change/20261128T120000Z"
    r = _run(ctx, root2, codes2, "--point", "implement_check", "--round-dir", sc, "--strict")
    expect(r, 0, "rendben a pont", problems=problems, label="small-change implement_check")
    inp = root2 / sc / "plugins/implement_check/attempt-01/04-lint/input.json"
    if not inp.is_file():
        problems.append("the folder of `small-change` is not `test-runs/small-change/<UTC>/plugins/implement_check/attempt-01/<instance>/`")
    elif json.loads(inp.read_text(encoding="utf-8"))["cycle"]["id"] is not None:
        problems.append("the input of `small-change` holds a cycle id")
    for phase, want in (("01", f"{CYCLE}/plugins"), ("06", f"{CYCLE}/plugins")):
        r = ctx.run([sys.executable, "-c", STAGE_PROBE, str(SCRIPTS), phase, CYCLE], cwd=root,
                    env=dict(os.environ, **GIT_ENV), stdin_devnull=True, timeout=60)
        staged = json.loads(r.stdout or "[]") if r.returncode == 0 else []
        if want not in staged:
            problems.append(f"the stage list of `{phase}` lacks the point's folder: {staged} {r.stderr[-300:]}")
    return done(ctx, problems)


def _implement_attempts(ctx):
    """E3 — `implement_check`: `FAIL_FIXABLE` → `exit 1`, the first run `attempt-01/`;
    `--attempt 2 --only <instance>` into a new subfolder, the other instances do not run again; `FAIL_FATAL`
    is a warning (`exit 0`), with `--strict` `exit 2`; `--only` and `--attempt` only on their
    own points."""
    problems = []
    root, codes = _project(ctx)
    rd = f"{CYCLE}/test-report/implement"
    _instance(root, "01-lint", "probe", run=[("implement_check", 10)],
              settings={"status": "FAIL_FIXABLE", "items": [{"id": "E501:app.py", "text": "line too long"}]})
    _instance(root, "02-types", "probe", run=[("implement_check", 20)])
    r = _run(ctx, root, codes, "--point", "implement_check", "--round-dir", rd)
    expect(r, 1, 'fixable-item: "01-lint: E501:app.py"', problems=problems, label="FAIL_FIXABLE")
    base = root / rd / "plugins/implement_check"
    if not (base / "attempt-01/01-lint/result.json").is_file() or not (base / "attempt-01/02-types").is_dir():
        problems.append("the first run did not go into `attempt-01/`")
    _instance(root, "01-lint", "probe", run=[("implement_check", 10)])
    before = len(_log(root))
    r = _run(ctx, root, codes, "--point", "implement_check", "--round-dir", rd, "--attempt", "2", "--only", "01-lint")
    expect(r, 0, "rendben a pont", problems=problems, label="--attempt 2 --only")
    again = _log(root)[before:]
    if [ln.split()[0] for ln in again] != ["01-lint"] or "attempt-02/01-lint" not in again[0]:
        problems.append(f"the second attempt: {again}")
    _instance(root, "03-fatal", "probe", run=[("implement_check", 30)], settings={"status": "FAIL_FATAL"})
    r = _run(ctx, root, codes, "--point", "implement_check", "--round-dir", rd, "--attempt", "3")
    expect(r, 0, "03-fatal", "FAIL_FATAL", "a fázis lezárható", problems=problems, label="FAIL_FATAL warning")
    r = _run(ctx, root, codes, "--point", "implement_check", "--round-dir", rd, "--attempt", "4", "--strict")
    expect(r, 2, "MEGÁLLÁS", problems=problems, label="FAIL_FATAL --strict")
    _instance(root, "04-gate", "probe", run=[("before_spec", 10)])
    r = _run(ctx, root, codes, "--point", "before_spec", "--cycle-dir", CYCLE, "--only", "04-gate")
    expect(r, 2, "--only", problems=problems, label="--only on a non-fixable point")
    r = _run(ctx, root, codes, "--point", "before_spec", "--cycle-dir", CYCLE, "--attempt", "2")
    expect(r, 2, "--attempt", problems=problems, label="--attempt on a point without attempts")
    return done(ctx, problems)


def _review_runs(ctx):
    """E14 — `spec_review`: `FAIL_FIXABLE` → `exit 1` in `run-01/attempt-01/`; the second
    call into a new `run-02/`; `--attempt 2` in the latest run; with the phase's accepted external
    review, `FAIL_FIXABLE` → `exit 2` (a new review round)."""
    problems = []
    root, codes = _project(ctx)
    _instance(root, "01-style", "probe", run=[("spec_review", 10)],
              settings={"status": "FAIL_FIXABLE", "items": [{"id": "S1", "text": "vague"}]})
    r = _run(ctx, root, codes, "--point", "spec_review", "--cycle-dir", CYCLE)
    expect(r, 1, 'fixable-item: "01-style: S1"', problems=problems, label="first run")
    base = root / CYCLE / "plugins/spec_review"
    if not (base / "run-01/attempt-01/01-style/result.json").is_file():
        problems.append("the first run did not go into `run-01/attempt-01/`")
    r = _run(ctx, root, codes, "--point", "spec_review", "--cycle-dir", CYCLE, "--attempt", "2", "--only", "01-style")
    if not (base / "run-01/attempt-02/01-style/result.json").is_file():
        problems.append("`--attempt 2` does not run in the latest run (`run-01/attempt-02/`)")
    r = _run(ctx, root, codes, "--point", "spec_review", "--cycle-dir", CYCLE)
    expect(r, 1, problems=problems, label="second quality check")
    if "már lefutott" in r.stdout or not (base / "run-02/attempt-01/01-style/result.json").is_file():
        problems.append("the second call did not go into a new `run-02/`")
    ext = root / CYCLE / "external-review"
    ext.mkdir(parents=True, exist_ok=True)
    (ext / "pr-1-spec.md").write_text(
        "# Külső review — PR #1 (spec)\n\n**Státusz:** Elfogadva\n**PR:** https://example.invalid/pr/1 (#1)\n"
        "**Tárgy:** spec\n**Célfázis:** 02\n**Review-ág:** `feature/cycle-01-x--review-02`\n"
        "**Átnézésre küldött commit:** `abc1234`\n**Előző PR:** —\n\nA piszkozat külső review-ja.\n",
        encoding="utf-8")
    r = _run(ctx, root, codes, "--point", "spec_review", "--cycle-dir", CYCLE)
    expect(r, 2, "/as-external-review-create", "MEGÁLLÁS", problems=problems, label="accepted review")
    return done(ctx, problems)


def _deploy_attempts(ctx):
    """E17 — `before_deploy` / `after_deploy` per deployment: the first run `attempt-01/`, a
    call again with the same number gives the recorded result, `--attempt 2` runs into a new subfolder,
    and reruns the instance."""
    problems = []
    root, codes = _project(ctx)
    _instance(root, "01-zap", "probe", run=[("before_deploy", 10), ("after_deploy", 10)])
    for point in ("before_deploy", "after_deploy"):
        base = root / CYCLE / "test-report/merge-deploy-test/plugins" / point
        r = _run(ctx, root, codes, "--point", point, "--cycle-dir", CYCLE)
        expect(r, 0, problems=problems, label=f"{point} first")
        r = _run(ctx, root, codes, "--point", point, "--cycle-dir", CYCLE)
        expect(r, 0, "már lefutott", problems=problems, label=f"{point} call again")
        n = len(_log(root))
        r = _run(ctx, root, codes, "--point", point, "--cycle-dir", CYCLE, "--attempt", "2")
        expect(r, 0, problems=problems, label=f"{point} --attempt 2")
        if "már lefutott" in r.stdout or len(_log(root)) != n + 1:
            problems.append(f"{point}: `--attempt 2` did not rerun the instance")
        for a in ("attempt-01", "attempt-02"):
            if not (base / a / "01-zap/result.json").is_file():
                problems.append(f"{point}: `{a}/01-zap/` is missing")
    return done(ctx, problems)


# ── the points in the installed skills ──────────────────────────────────────────

SKILL_OF_PHASE = {"brainstorm": "brainstorm", "project_setup": "00-project-setup", "cycle_open": "01-add-cycles", "spec": "02-write-spec", "plan_code": "03a-write-code-plan",
                  "plan_test": "03b-write-test-plan", "tasks": "04-write-tasks", "analyze": "05-analyze",
                  "implement": "06-implement", "validate": "07-validate", "doc_sync": "08-doc-sync",
                  "merge_deploy_test": "09-merge-deploy-test", "create_pr": "09a-create-pr", "merge": "09b-merge",
                  "manual_test_plan": "manual-test-plan"}
CLOSE_HEAD = {"hu": "### Fázis-záró commit", "en": "### Phase-closing commit"}


def _phase_calls(ctx):
    """E7, E14, E15, E17 — in the installed tree (hu-hu, en-en): the call of every catalogue point
    (`plugin-run.py --point <point>`) stands in its phase's skill, for the `after_` points the `--stopped`
    branch too; `after_spec` of 02 stands before the phase-closing commit, and the external review block has no
    `after_` call; `as-validate` and `as-validate-quick-flow` do not call the deploy points;
    `as-quick-flow` and `as-small-change` only `implement_check` (and the validate points),
    `small-change` with `--strict`; in 09 `after_deploy` after 3/c and after the green loop too
    with `--attempt`, the `--deploy-skip` branch states that the two deploy points do not run there."""
    from . import layout
    from .matrix import Combo
    sys.path.insert(0, str(SCRIPTS))
    import plugin_loader as pl  # noqa: E402
    problems = []
    for lang in ("hu", "en"):
        root = ctx.workdir / f"inst-{lang}"
        root.mkdir()
        res = layout.install(Combo("claude", lang, lang), root, extra_args=["--sdd-mode", "isolated"])
        if res.returncode != 0:
            problems.append(f"{lang}: the installation failed — {(res.stdout + res.stderr)[-300:]}")
            continue
        sk = lambda name: (root / ".claude" / "skills" / f"as-{name}" / "SKILL.md").read_text(encoding="utf-8")  # noqa: E731
        for phase, point in pl.POINTS:
            text = sk(SKILL_OF_PHASE[phase])
            if f"plugin-run.py --point {point}" not in text:
                problems.append(f"{lang}: the `{point}` call is not in the `as-{SKILL_OF_PHASE[phase]}` skill")
            # `after_cycle_open` and `after_manual_test_plan` have no stop branch (no point
            # before them)
            if point.startswith("after_") and point not in ("after_cycle_open", "after_manual_test_plan") \
                    and "--stopped" not in text:
                problems.append(f"{lang}: the `as-{SKILL_OF_PHASE[phase]}` skill has no `--stopped` branch ({point})")
        spec = sk("02-write-spec")
        if spec.find("--point after_spec") < 0 or spec.find("--point after_spec") > spec.find(CLOSE_HEAD[lang]):
            problems.append(f"{lang}: in 02 `after_spec` does not stand before the phase-closing commit")
        er = root / ".claude" / "alespec-blocks" / "external-review-input.md"
        if er.is_file() and "plugin-run.py --point after_" in er.read_text(encoding="utf-8"):
            problems.append(f"{lang}: the external review block calls an `after_` point")
        for name in ("07-validate", "validate-quick-flow"):
            text = sk(name)
            if "before_deploy" in text or "after_deploy" in text:
                problems.append(f"{lang}: `as-{name}` mentions a deploy point")
        allowed = {"implement_check", "before_validate", "validate_scan", "after_validate"}
        for name in ("quick-flow", "small-change"):
            found = set(re.findall(r"plugin-run\.py --point (\w+)", sk(name)))
            if not found or found - allowed:
                problems.append(f"{lang}: the points of `as-{name}`: {sorted(found)}")
        if "--point implement_check --strict" not in sk("small-change"):
            problems.append(f"{lang}: small-change does not call `implement_check` with `--strict`")
        nine = sk("09-merge-deploy-test")
        if nine.count("--point after_deploy --cycle-dir specs/cycle-NN-<cycle-name> --attempt <N>") < 2:
            problems.append(f"{lang}: in 09 `after_deploy` does not run after 3/c and after the green loop too")
        if nine.count("--point before_deploy --cycle-dir specs/cycle-NN-<cycle-name> --attempt <N>") != 1:
            problems.append(f"{lang}: in 09 the `before_deploy` call does not stand in exactly one place")
        skip = "A kihagyott telepítésnél a `before_deploy` és az `after_deploy` nem fut" if lang == "hu" else \
            "On the skipped deployment `before_deploy` and `after_deploy` do not run"
        if skip not in nine:
            problems.append(f"{lang}: the 09 `--deploy-skip` branch does not state that the deploy points do not run")
    return done(ctx, problems)


# ── the input's cycle data ──────────────────────────────────────────────────────

PLAN_HU = """# Terv

## Teszt-forgatókönyvek

#### TS-01 [remote] — Bejelentkezés jó jelszóval  (DoD-01, DoD-02)

**Mit tesztelünk:** a helyes jelszóval a felhasználó tokent kap, a hibással nem
**Előfeltétel:** a stack fut, a `demo` felhasználó létezik

| # | Lépés | Hívás | Elvárt eredmény |
|---|---|---|---|
| 1 | bejelentkezés | `curl -s http://localhost:8080/login` | `200`, `token` mező |
| 2 | hibás jelszó | `curl -s http://localhost:8080/login?bad` | `401` |

**Takarítás:** nincs

#### TS-02 — Kijelentkezés  (DoD-03)

**Mit tesztelünk:** a kijelentkezés után a token érvénytelen
**Előfeltétel:** a `TS-01` tokenje

| # | Lépés | Hívás | Elvárt eredmény |
|---|---|---|---|
| 1 | kijelentkezés | `curl -s http://localhost:8080/logout` | `204` |

**Takarítás:** nincs

## Teszt-fájlok

**Teszt-esetek:** `test_login_ok` → `TS-01` · `test_logout` → `TS-02` · `test_hash` → `TC-01`
"""

PLAN_EN = """# Plan

## Test scenarios

#### TS-01 [local] — Login with the right password  (DoD-01)

**What we test:** with the right password the user gets a token
**Prerequisite:** the stack runs

| # | Step | Call | Expected result |
|---|---|---|---|
| 1 | log in | `curl -s http://localhost:8080/login` | `200`, a `token` field |

**Cleanup:** none
"""

EN_PROBE = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import lang_keys
lang_keys._CACHE = lang_keys.load_keys("en")
import doc_parsers
print(json.dumps(doc_parsers.ts_scenarios(open(sys.argv[2], encoding="utf-8").read())))
"""


def _input_fields(ctx):
    """E2 — the input's cycle data: `cycle.round` at all three validate points (with the round's number
    and path); under `--stopped` `point.stopped: true`, without it no `stopped`; with `plan.md`
    `cycle.scenarios` (id, scope, name, DoDs, fields, steps) and `cycle.test_cases`,
    without it neither; `ts_scenarios` gives the language-independent keys on an English plan too."""
    problems = []
    root, codes = _project(ctx)
    _instance(root, "01-p", "probe", run=[(p, 10) for p in ("before_validate", "validate_scan", "after_validate",
                                                           "after_spec")])
    rd = "specs/cycle-01-x/test-report/validate/round-02"
    base = f"{rd}/plugins"

    def inp(point):
        return _result(root, f"{base}/{point}/01-p/input.json")

    for point in ("before_validate", "validate_scan", "after_validate"):
        r = _run(ctx, root, codes, "--point", point, "--round-dir", rd)
        expect(r, 0, problems=problems, label=point)
        data = inp(point)
        if data["cycle"].get("round") != {"number": 2, "dir": rd}:
            problems.append(f"{point}: the `cycle.round` {data['cycle'].get('round')!r}")
        if "stopped" in data["point"]:
            problems.append(f"{point}: `point.stopped` stands in the real closing")
        if "scenarios" in data["cycle"] or "test_cases" in data["cycle"]:
            problems.append(f"{point}: without `plan.md`, `scenarios` / `test_cases` stand in the input")
    (root / "specs/cycle-01-x/plan.md").write_text(PLAN_HU, encoding="utf-8")
    rd3 = "specs/cycle-01-x/test-report/validate/round-03"
    r = _run(ctx, root, codes, "--point", "after_validate", "--round-dir", rd3, "--stopped")
    expect(r, 0, problems=problems, label="after_validate --stopped")
    data = _result(root, f"{rd3}/plugins/after_validate/01-p/input.json")
    if data["point"].get("stopped") is not True:
        problems.append(f"--stopped: the `point` {data['point']!r}")
    sc = data["cycle"].get("scenarios") or []
    want1 = {"id": "TS-01", "scope": "remote", "name": "Bejelentkezés jó jelszóval", "dods": ["DoD-01", "DoD-02"],
             "what": "a helyes jelszóval a felhasználó tokent kap, a hibással nem",
             "prerequisite": "a stack fut, a `demo` felhasználó létezik", "cleanup": "nincs",
             "steps": [{"step": "bejelentkezés", "call": "`curl -s http://localhost:8080/login`",
                        "expected": "`200`, `token` mező"},
                       {"step": "hibás jelszó", "call": "`curl -s http://localhost:8080/login?bad`",
                        "expected": "`401`"}]}
    if len(sc) != 2 or sc[0] != want1:
        problems.append(f"the `cycle.scenarios`: {json.dumps(sc, ensure_ascii=False)[:600]}")
    elif sc[1]["scope"] is not None or sc[1]["name"] != "Kijelentkezés" or len(sc[1]["steps"]) != 1:
        problems.append(f"`TS-02` (without a label): {sc[1]!r}")
    tc = data["cycle"].get("test_cases")
    if tc != {"test_login_ok": ["TS-01"], "test_logout": ["TS-02"], "test_hash": ["TC-01"]}:
        problems.append(f"the `cycle.test_cases`: {tc!r}")
    r = _run(ctx, root, codes, "--point", "after_spec", "--cycle-dir", "specs/cycle-01-x")
    data = _result(root, "specs/cycle-01-x/plugins/after_spec/01-p/input.json")
    if "round" in data["cycle"] or len(data["cycle"].get("scenarios") or []) != 2:
        problems.append(f"after_spec: the `cycle` {sorted(data['cycle'])}")
    en = ctx.workdir / "plan-en.md"
    en.write_text(PLAN_EN, encoding="utf-8")
    r = ctx.run([sys.executable, "-c", EN_PROBE, str(SCRIPTS), str(en)], cwd=ctx.workdir,
                env=dict(os.environ, **GIT_ENV), stdin_devnull=True, timeout=60)
    try:
        got = json.loads(r.stdout)
    except ValueError:
        got = []
    want = [{"id": "TS-01", "scope": "local", "name": "Login with the right password", "dods": ["DoD-01"],
             "what": "with the right password the user gets a token", "prerequisite": "the stack runs",
             "cleanup": "none", "steps": [{"step": "log in", "call": "`curl -s http://localhost:8080/login`",
                                           "expected": "`200`, a `token` field"}]}]
    if got != want:
        problems.append(f"the English plan's `ts_scenarios`: {r.stdout[:400]} {r.stderr[-300:]}")
    return done(ctx, problems)


# ── the source points (`spec_sources`, `plan_code_sources`, `plan_test_sources`) ──

SRC_BASE = f"{CYCLE}/plugins/spec_sources"


def _src_run(ctx, root, codes, *extra):
    return _run(ctx, root, codes, "--point", "spec_sources", "--cycle-dir", CYCLE, *extra)


def _src_project(ctx, status="FAIL_FATAL"):
    root, codes = _project(ctx)
    _instance(root, "01-confluence", "probe", run=[("spec_sources", 10)],
              settings={"status": status, "reports": ["sources.md"]})
    _instance(root, "02-wiki", "probe", run=[("spec_sources", 20)], settings={"reports": ["sources.md"]})
    return root, codes


def _src_fail_exit1(ctx):
    """The source point's failure — both `FAIL_FATAL` and `FAIL_FIXABLE` — is `exit 1` (the phase asks), the failed instance
    in a `source-failed:` line, and the exact command of the next step (`SOURCE-RETRY: 1/3`, `--attempt 2 --only`)."""
    problems = []
    for status in ("FAIL_FATAL", "FAIL_FIXABLE"):
        root, codes = _src_project(ctx, status)
        r = _src_run(ctx, root, codes)
        expect(r, 1, 'source-failed: "01-confluence"', "SOURCE-RETRY: 1/3", "--attempt 2 --only 01-confluence",
               problems=problems, label=status)
        if 'source-failed: "02-wiki"' in r.stdout:
            problems.append(f"{status}: the green instance stands as failed too")
        import shutil
        shutil.rmtree(root)
    return done(ctx, problems)


def _src_only_retry(ctx):
    """The retry: `--attempt 2 --only <instance>` runs only the failed instance, into `attempt-02/`."""
    problems = []
    root, codes = _src_project(ctx)
    _src_run(ctx, root, codes)
    _instance(root, "01-confluence", "probe", run=[("spec_sources", 10)], settings={"reports": ["sources.md"]})
    before = len(_log(root))
    r = _src_run(ctx, root, codes, "--attempt", "2", "--only", "01-confluence")
    expect(r, 0, problems=problems, label="--attempt 2 --only")
    again = _log(root)[before:]
    if [ln.split()[0] for ln in again] != ["01-confluence"] or "attempt-02/01-confluence" not in again[0]:
        problems.append(f"the second attempt: {again}")
    return done(ctx, problems)


def _src_reentry_latest(ctx):
    """Re-entry (a call without a switch) gets the recorded result of the latest attempt — not that of
    `attempt-01/`, and it does not rerun."""
    problems = []
    root, codes = _src_project(ctx)
    _src_run(ctx, root, codes)
    _instance(root, "01-confluence", "probe", run=[("spec_sources", 10)], settings={"reports": ["sources.md"]})
    _src_run(ctx, root, codes, "--attempt", "2", "--only", "01-confluence")
    before = len(_log(root))
    r = _src_run(ctx, root, codes)
    expect(r, 0, "attempt-02", problems=problems, label="re-entry")
    if _log(root)[before:]:
        problems.append(f"the re-entry reran: {_log(root)[before:]}")
    return done(ctx, problems)


def _src_restart_after_stop(ctx):
    """The stop: `--mark-stopped` closes the latest attempt as a stop (`exit 0`); calling again without a
    switch reruns the point in a new attempt (`attempt-02/`), the attempt counter restarts
    (`SOURCE-RETRY: 1/3`); `--mark-stopped` on another point is an error."""
    problems = []
    root, codes = _src_project(ctx)
    _src_run(ctx, root, codes)
    r = _src_run(ctx, root, codes, "--mark-stopped")
    expect(r, 0, "spec_sources", problems=problems, label="--mark-stopped")
    st = _result(root, f"{SRC_BASE}/attempt-01/plugin-run.json")
    if st.get("exit") != 2 or not st.get("marked_stopped"):
        problems.append(f"the stop's state: exit={st.get('exit')} marked={st.get('marked_stopped')}")
    before = len(_log(root))
    r = _src_run(ctx, root, codes)
    expect(r, 1, "SOURCE-RETRY: 1/3", "--attempt 3", problems=problems, label="restart")
    again = _log(root)[before:]
    if len(again) != 2 or any("attempt-02/" not in ln for ln in again):
        problems.append(f"the restart did not run in a new attempt: {again}")
    r = _run(ctx, root, codes, "--point", "before_spec", "--cycle-dir", CYCLE, "--mark-stopped")
    expect(r, 2, "--mark-stopped", problems=problems, label="--mark-stopped not on a source point")
    return done(ctx, problems)


def _src_attempts(ctx):
    """The attempt folder: `<cycle>/plugins/spec_sources/attempt-NN/<instance>/` (the report too); after three
    failed attempts the output states that the attempts ran out."""
    problems = []
    root, codes = _src_project(ctx)
    _src_run(ctx, root, codes)
    for name in ("01-confluence/result.json", "01-confluence/sources.md", "02-wiki/result.json"):
        if not (root / SRC_BASE / "attempt-01" / name).is_file():
            problems.append(f"missing: attempt-01/{name}")
    _src_run(ctx, root, codes, "--attempt", "2", "--only", "01-confluence")
    r = _src_run(ctx, root, codes, "--attempt", "3", "--only", "01-confluence")
    expect(r, 1, "SOURCE-RETRY: 3/3", "elfogytak", problems=problems, label="the limit")
    return done(ctx, problems)


def _check_secret_placeholder(ctx):
    """`--check` prepares the place of the instance's secret names (`plugin_settings` `*_env`): a name not yet
    present anywhere goes into `.alespec-secrets/local.env` as an empty line (the file is created, with a header comment),
    with a `🔑` line in the output; a repeated call does not duplicate; it does not touch a name present in the environment
    or already filled in; it writes no value."""
    problems = []
    root, codes = _project(ctx)
    _instance(root, "02-probe-secret", "probe", run=[("validate_scan", 10)],
              settings={"token_env": "PROBE_SECRET_02_TOKEN", "user_env": "PROBE_SECRET_02_USER",
                        "url_env": "FROM_ENV_02_URL"})
    r = _run(ctx, root, codes, "--check", "02-probe-secret", env={"FROM_ENV_02_URL": "https://x"})
    f = root / ".alespec-secrets" / "local.env"
    text = f.read_text(encoding="utf-8") if f.is_file() else ""
    lines = [ln for ln in text.splitlines() if not ln.startswith("#")]
    if lines != ["PROBE_SECRET_02_TOKEN=", "PROBE_SECRET_02_USER="] or not text.startswith("#"):
        problems.append(f"the local.env: {text!r}")
    if "🔑" not in r.stdout or "PROBE_SECRET_02_TOKEN=" not in r.stdout:
        problems.append(f"the 🔑 line is not in the output: {r.stdout[-300:]}")
    f.write_text(text.replace("PROBE_SECRET_02_TOKEN=", "PROBE_SECRET_02_TOKEN=s3cr3t"), encoding="utf-8")
    r = _run(ctx, root, codes, "--check", "02-probe-secret", env={"FROM_ENV_02_URL": "https://x"})
    again = f.read_text(encoding="utf-8")
    if again.count("PROBE_SECRET_02_USER=") != 1 or "PROBE_SECRET_02_TOKEN=s3cr3t" not in again or "FROM_ENV" in again:
        problems.append(f"after the repeated call: {again!r}")
    if "🔑" in r.stdout or "s3cr3t" in r.stdout + r.stderr:
        problems.append(f"the repeated call's output: {r.stdout[-300:]}")
    return done(ctx, problems)


# ── SRC1 — the source point in the document (`analyze-gate-check.py`) ───────────

SRC_SPEC = "# Spec\n\nx\n\n## Ideiglenes szerkezetek\n\nnincs ideiglenes szerkezet\n"


def _src1_project(ctx, runs, spec_extra=""):
    """`runs`: [(attempt, instance, status)] → `<cycle>/plugins/spec_sources/attempt-NN/<instance>/result.json`."""
    root = ctx.workdir / f"src1-{len(list(ctx.workdir.iterdir()))}"
    c = root / CYCLE
    c.mkdir(parents=True)
    (root / "conventions.md").write_text("# Projekt konvenciók\n", encoding="utf-8")
    (c / "spec.md").write_text(SRC_SPEC + spec_extra, encoding="utf-8")
    for n, inst, status in runs:
        d = c / "plugins" / "spec_sources" / f"attempt-{n:02d}" / inst
        d.mkdir(parents=True, exist_ok=True)
        (d / "result.json").write_text(json.dumps({"contract": 1, "status": status, "message": "x",
                                                   "items": [], "reports": []}), encoding="utf-8")
    return root


def _src1(ctx, root):
    return _run(ctx, root, root, CYCLE, "--temp-only", "--conventions", "conventions.md",
                script="analyze-gate-check.py")


SRC1_SEC = "\n## Források — üzleti követelmények\n\n"


def _src1_missing_section(ctx):
    """`SRC1`: with a `PASS` instance, without the Sources subsection Must fix; with the subsection green."""
    problems = []
    root = _src1_project(ctx, [(1, "01-confluence", "PASS")])
    expect(_src1(ctx, root), 1, "SRC1", "01-confluence", problems=problems, label="without subsection")
    (root / CYCLE / "spec.md").write_text(SRC_SPEC + SRC1_SEC + "- 01-confluence: Számlázás — https://wiki/x\n",
                                          encoding="utf-8")
    expect(_src1(ctx, root), 0, "SRC1", problems=problems, label="with subsection")
    return done(ctx, problems)


def _src1_instance_missing(ctx):
    """`SRC1`: two instances ran, only one's row in the subsection → Must fix with the other's name."""
    problems = []
    root = _src1_project(ctx, [(1, "01-confluence", "PASS"), (1, "02-wiki", "PASS")],
                         SRC1_SEC + "- 01-confluence: Számlázás — https://wiki/x\n")
    r = _src1(ctx, root)
    expect(r, 1, "02-wiki", problems=problems, label="missing instance row")
    return done(ctx, problems)


def _src1_no_source_line_ok(ctx):
    """`SRC1`: a failed (or `SKIPPED`) instance is green with a `nincs forrás — <reason>` row."""
    problems = []
    root = _src1_project(ctx, [(1, "01-confluence", "FAIL_FATAL")],
                         SRC1_SEC + "- 01-confluence: nincs forrás — a szerver nem érhető el\n")
    expect(_src1(ctx, root), 0, problems=problems, label="no source")
    return done(ctx, problems)


def _src1_no_instance_no_section(ctx):
    """`SRC1`: without an instance that ran the subsection is not needed (green); the `--paths-only` output does not change."""
    problems = []
    root = _src1_project(ctx, [])
    expect(_src1(ctx, root), 0, problems=problems, label="without instance")
    r = _run(ctx, root, root, CYCLE, "--paths-only", script="analyze-gate-check.py")
    if "SRC1" in r.stdout + r.stderr:
        problems.append("SRC1 stands in the `--paths-only` output")
    return done(ctx, problems)


def _src1_section_without_run(ctx):
    """`SRC1`: a Sources subsection standing without an instance that ran is Must fix (the source cannot be verified)."""
    problems = []
    root = _src1_project(ctx, [], SRC1_SEC + "- 01-confluence: Számlázás — https://wiki/x\n")
    expect(_src1(ctx, root), 1, "SRC1", problems=problems, label="subsection without a run")
    return done(ctx, problems)


def _src1_two_instances_retry(ctx):
    """`SRC1`: two instances in `attempt-01/`, only the retried one in `attempt-02/` — the set of instances that ran
    is both; both rows are needed."""
    problems = []
    root = _src1_project(ctx, [(1, "01-confluence", "FAIL_FATAL"), (1, "02-wiki", "PASS"), (2, "01-confluence", "PASS")],
                         SRC1_SEC + "- 01-confluence: Számlázás — https://wiki/x\n")
    expect(_src1(ctx, root), 1, "02-wiki", problems=problems, label="after the retry")
    (root / CYCLE / "spec.md").write_text(SRC_SPEC + SRC1_SEC + "- 01-confluence: Számlázás — https://wiki/x\n"
                                          "- 02-wiki: Fogalomtár — https://wiki/y\n", encoding="utf-8")
    expect(_src1(ctx, root), 0, problems=problems, label="with both rows")
    return done(ctx, problems)


def _missed_point(ctx):
    """An instance wired in later: the running cycle is already past its point (`after_plan_test` ran without it)
    → `--check` states it in a `⚠` line, and prints the make-up command (`--only`); the make-up runs only the new
    instance, the earlier result stays; after that `--check` no longer warns, and calling the point
    again without `--only` gets the "already ran" answer."""
    problems = []
    root, codes = _project(ctx, "missed")
    _instance(root, "01-early", "probe", run=[("after_plan_test", 10)])
    r = _run(ctx, root, codes, "--point", "after_plan_test", "--cycle-dir", CYCLE)
    expect(r, 0, problems=problems, label="the point's first run")
    _instance(root, "02-late", "probe", run=[("after_plan_test", 20)])
    r = _run(ctx, root, codes, "--check", "02-late")
    want = f"--point after_plan_test --cycle-dir {CYCLE} --only 02-late"
    expect(r, 0, "02-late", "after_plan_test", want, problems=problems, label="the check warns")
    r = _run(ctx, root, codes, "--point", "after_plan_test", "--cycle-dir", CYCLE, "--only", "02-late")
    expect(r, 0, "02-late", problems=problems, label="the make-up")
    log = (root / ".probe-log").read_text(encoding="utf-8").splitlines()
    runs = [x.split()[0] for x in log if " run after_plan_test " in x]
    if runs != ["01-early", "02-late"]:
        problems.append(f"the make-up did not run only the new instance: {runs}")
    rec = json.loads((root / CYCLE / "plugins" / "after_plan_test" / "plugin-run.json").read_text(encoding="utf-8"))
    if {st["instance"] for st in rec.get("order", [])} != {"01-early", "02-late"} or len(rec.get("results", {})) != 2:
        problems.append(f"the point's record did not keep the earlier result: {rec.get('order')} {rec.get('results')}")
    r = _run(ctx, root, codes, "--check", "02-late")
    if "--only 02-late" in r.stdout:
        problems.append("the check still warns after the make-up")
    r = _run(ctx, root, codes, "--point", "after_plan_test", "--cycle-dir", CYCLE)
    if len([x for x in (root / ".probe-log").read_text(encoding="utf-8").splitlines()
            if " run after_plan_test " in x]) != 2:
        problems.append("calling the point again without --only reran it")
    return done(ctx, problems)



# ── list35: the two new source points, `warnings`, `on_fatal: ask`, `skip_in_ci` running with the model ──

def _src_new_anchors(ctx):
    """E5 — the `cycle_open_sources` (`01`) and `implement_sources` (`06`) source points: the failure is `exit 1`
    (`source-failed:`, `SOURCE-RETRY: 1/3`), the folder `<cycle>/plugins/<point>/attempt-01/<instance>/`."""
    problems = []
    for point in ("cycle_open_sources", "implement_sources"):
        root, codes = _project(ctx, name=f"new-{point}")
        _instance(root, "01-jira-read", "probe", run=[(point, 10)], settings={"status": "FAIL_FATAL"})
        _instance(root, "02-kb", "probe", run=[(point, 20)])
        r = _run(ctx, root, codes, "--point", point, "--cycle-dir", CYCLE)
        expect(r, 1, 'source-failed: "01-jira-read"', "SOURCE-RETRY: 1/3", "--attempt 2 --only 01-jira-read",
               problems=problems, label=point)
        if not (root / CYCLE / "plugins" / point / "attempt-01" / "02-kb" / "result.json").is_file():
            problems.append(f"{point}: the folder is not `<cycle>/plugins/{point}/attempt-01/<instance>/`")
        r = _run(ctx, root, codes, "--point", point, "--cycle-dir", CYCLE, "--mark-stopped")
        expect(r, 0, problems=problems, label=f"{point} --mark-stopped")
    return done(ctx, problems)


def _src_setup_point(ctx):
    """E14 — the cycle-less `project_setup_sources` (the second run of `/as-project-setup`): it runs without
    `--cycle-dir`, the folder is `specs/project-setup/plugins/project_setup_sources/attempt-01/<instance>/`, the input
    has no `cycle`, the point's phase is `project_setup`; the failure is `exit 1` (`source-failed:`, the `SOURCE-RETRY` command
    without `--cycle-dir`), after `--mark-stopped` the next call is a new attempt, the successful run is `exit 0`."""
    problems = []
    point = "project_setup_sources"
    root, codes = _project(ctx, name="setup-point")
    _instance(root, "01-design", "probe", run=[(point, 10)], settings={"status": "FAIL_FATAL"})
    _instance(root, "02-kb", "probe", run=[(point, 20)])
    r = _run(ctx, root, codes, "--point", point)
    expect(r, 1, 'source-failed: "01-design"', "SOURCE-RETRY: 1/3", "--attempt 2 --only 01-design",
           problems=problems, label="failure")
    if "--cycle-dir" in r.stdout + r.stderr:
        problems.append("the cycle-less point's command holds `--cycle-dir`")
    base = root / "specs" / "project-setup" / "plugins" / point
    inp = base / "attempt-01" / "02-kb" / "input.json"
    if not inp.is_file():
        problems.append("the folder is not `specs/project-setup/plugins/project_setup_sources/attempt-01/<instance>/`")
    else:
        data = json.loads(inp.read_text(encoding="utf-8"))
        if "cycle" in data or (data.get("point") or {}).get("phase") != "project_setup":
            problems.append(f"the input: cycle={data.get('cycle')!r}, point={data.get('point')!r}")
    expect(_run(ctx, root, codes, "--point", point, "--mark-stopped"), 0, problems=problems, label="--mark-stopped")
    _instance(root, "01-design", "probe", run=[(point, 10)])
    r = _run(ctx, root, codes, "--point", point)
    expect(r, 0, problems=problems, label="new attempt, PASS")
    if not (base / "attempt-02" / "01-design" / "result.json").is_file():
        problems.append("the call after the stop did not run in `attempt-02/`")
    return done(ctx, problems)


def _question_point(ctx):
    """The question anchor `brainstorm_sources` (`/as-brainstorm`): `--query` is required there and refused
    elsewhere; without a cycle, the folder is `.as-brainstorm/plugins/brainstorm_sources/run-NN/<instance>/`, the
    input carries `point.query` and no `cycle`; every call is a new `run-NN/`; a `FAIL_FATAL` only warns (`exit 0`);
    with no instance bound the call is `exit 0` too."""
    problems = []
    point = "brainstorm_sources"
    root, codes = _project(ctx, name="question-point")
    expect(_run(ctx, root, codes, "--point", point), 2, "--query", problems=problems, label="no --query")
    expect(_run(ctx, root, codes, "--point", point, "--query", "x"), 0, "nincs bekötött", problems=problems,
           label="none bound")
    expect(_run(ctx, root, codes, "--point", "after_spec", "--cycle-dir", CYCLE, "--query", "x"), 2,
           "brainstorm_sources", problems=problems, label="--query elsewhere")
    _instance(root, "01-conf", "probe", run=[(point, 20)])
    _instance(root, "02-down", "probe", run=[(point, 30)], settings={"status": "FAIL_FATAL"})
    r = _run(ctx, root, codes, "--point", point, "--query", "cert renewal")
    expect(r, 0, "01-conf (probe, command): PASS", "02-down", "figyelmeztetés", problems=problems,
           label="question, one failing")
    base = root / ".as-brainstorm" / "plugins" / point
    expect(_run(ctx, root, codes, "--point", point, "--query", "AD-12"), 0, problems=problems, label="second question")
    for run, query in (("run-02", "cert renewal"), ("run-03", "AD-12")):
        inp = base / run / "01-conf" / "input.json"
        if not inp.is_file():
            problems.append(f"no `.as-brainstorm/plugins/brainstorm_sources/{run}/01-conf/input.json`")
            continue
        data = json.loads(inp.read_text(encoding="utf-8"))
        pt = data.get("point") or {}
        if "cycle" in data or pt.get("phase") != "brainstorm" or pt.get("query") != query:
            problems.append(f"{run}: the input: cycle={data.get('cycle')!r}, point={pt!r}")
    return done(ctx, problems)


def _warnings(ctx):
    """E5b — the response's `warnings` field: with `PASS` and `SKIPPED` too a `⚠ <instance>: <text>` line, and
    in `plugin-run-summary.json`; a response without `warnings` runs as today; a non-list `warnings` is an
    invalid response (`FAIL_FATAL`)."""
    problems = []
    root, codes = _project(ctx)
    _instance(root, "01-jira", "probe", run=[("after_spec", 10)], settings={"warnings": ["AD-3: no transition to In Sdd Spec"]})
    _instance(root, "02-conf", "probe", run=[("after_spec", 20)],
              settings={"status": "SKIPPED", "warnings": ["Confluence unreachable — rerun with --only 02-conf"]})
    _instance(root, "03-plain", "probe", run=[("after_spec", 30)])
    r = _run(ctx, root, codes, "--point", "after_spec", "--cycle-dir", CYCLE)
    expect(r, 0, "⚠ 01-jira: AD-3: no transition to In Sdd Spec",
           "⚠ 02-conf: Confluence unreachable — rerun with --only 02-conf", "03-plain (probe, command): PASS",
           problems=problems, label="PASS + SKIPPED warnings")
    if "⚠ 03-plain" in r.stdout + r.stderr:
        problems.append("the instance without `warnings` has a ⚠ line too")
    summ = _result(root, f"{CYCLE}/plugins/after_spec/plugin-run-summary.json")
    got = {x["instance"]: x.get("warnings") for x in summ["results"]}
    if got.get("01-jira") != ["AD-3: no transition to In Sdd Spec"] or got.get("03-plain") != []:
        problems.append(f"the summary's `warnings` field: {got}")
    root2, codes2 = _project(ctx, name="bad-warn")
    _instance(root2, "01-bad", "probe", run=[("after_spec", 10)],
              settings={"raw": json.dumps({"contract": 1, "status": "PASS", "message": "x", "warnings": "oops"})})
    r = _run(ctx, root2, codes2, "--point", "after_spec", "--cycle-dir", CYCLE)
    expect(r, 2, "01-bad (probe, command): FAIL_FATAL", "warnings", problems=problems, label="invalid warnings")
    return done(ctx, problems)


def _on_fatal_ask(ctx):
    """E5b — `on_fatal: ask` on `validate_scan`: `FAIL_FATAL` is `exit 2` with a `fatal-ask:` line and the
    commands of the three choices; the retry (`--only`) runs only the instance, the others' results stay;
    continuing (`--accept-skip … --reason`) gives `SKIPPED` in the summary with a `user_decision` field and a `⚠` line;
    without `on_fatal` today's stop; `on_fatal` on another point is a warning; an invalid value is an error."""
    problems = []
    # 1. retry
    root, codes = _project(ctx, name="ask-retry")
    _instance(root, "01-review", "probe", run=[("validate_scan", 10)], settings={"status": "FAIL_FATAL"}, on_fatal="ask")
    _instance(root, "02-lint", "probe", run=[("validate_scan", 20)])
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 2, 'fatal-ask: "01-review"', "--only 01-review", "--accept-skip 01-review --reason",
           problems=problems, label="ask: FAIL_FATAL")
    _instance(root, "01-review", "probe", run=[("validate_scan", 10)], on_fatal="ask")
    before = len(_log(root))
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND, "--only", "01-review")
    expect(r, 0, "01-review (probe, command): PASS", "02-lint (probe, command): PASS",
           problems=problems, label="ask: retry")
    again = [ln.split()[0] for ln in _log(root)[before:]]
    if again != ["01-review"]:
        problems.append(f"the retry did not run only the instance: {again}")
    # 2. continuing without it
    root, codes = _project(ctx, name="ask-skip")
    _instance(root, "01-review", "probe", run=[("validate_scan", 10)], settings={"status": "FAIL_FATAL"}, on_fatal="ask")
    _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND)
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND, "--accept-skip", "01-review")
    expect(r, 2, "--reason", problems=problems, label="--accept-skip without a reason")
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND, "--accept-skip", "01-review",
             "--reason", "Confluence down, review later")
    expect(r, 0, "⚠ 01-review", "Confluence down, review later", problems=problems, label="--accept-skip")
    summ = _result(root, f"{ROUND}/plugins/validate_scan/plugin-run-summary.json")
    res = summ["results"][0]
    if res["status"] != "SKIPPED" or (res.get("user_decision") or {}).get("status") != "FAIL_FATAL":
        problems.append(f"the summary: {res}")
    r = _run(ctx, root, codes, "--point", "after_validate", "--round-dir", ROUND, "--accept-skip", "01-review",
             "--reason", "x")
    expect(r, 2, "validate_scan", problems=problems, label="--accept-skip on another point")
    # 3. without on_fatal: today's stop
    root, codes = _project(ctx, name="ask-none")
    _instance(root, "01-review", "probe", run=[("validate_scan", 10)], settings={"status": "FAIL_FATAL"})
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 2, problems=problems, label="without on_fatal")
    if "fatal-ask:" in r.stdout:
        problems.append("a `fatal-ask:` line came even without `on_fatal`")
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND, "--accept-skip", "01-review",
             "--reason", "x")
    expect(r, 2, "01-review", problems=problems, label="--accept-skip without `on_fatal: ask`")
    # 4. another point, invalid value
    _instance(root, "02-other", "probe", run=[("after_spec", 10)], on_fatal="ask")
    _instance(root, "03-bad", "probe", run=[("validate_scan", 30)], on_fatal="maybe")
    r = _run(ctx, root, codes, "list", script="plugin_loader.py")
    expect(r, 0, "on_fatal: ask", "validate_scan", "stop | ask", problems=problems, label="plugin tree")
    return done(ctx, problems)


def _skip_in_ci_model(ctx):
    """E5b — on CI (`CI=true`) an `mcp` instance with `skip_in_ci: true` is `SKIPPED` without a model call (no
    `exit 3`); outside CI, and on CI without `skip_in_ci`, it asks for a call (`exit 3`)."""
    problems = []
    root, codes = _project(ctx)
    _code(codes, "mcp", typ="mcp")
    _instance(root, "01-review", "mcp", run=[("validate_scan", 10)], settings={"skip_in_ci": True})
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND, env={"CI": "true"})
    expect(r, 0, "01-review (mcp, mcp): SKIPPED — skip_in_ci", problems=problems, label="CI + skip_in_ci")
    root, codes = _project(ctx, name="no-ci")
    _code(codes, "mcp", typ="mcp")
    _instance(root, "01-review", "mcp", run=[("validate_scan", 10)], settings={"skip_in_ci": True})
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 3, problems=problems, label="without CI")
    root, codes = _project(ctx, name="ci-no-flag")
    _code(codes, "mcp", typ="mcp")
    _instance(root, "01-review", "mcp", run=[("validate_scan", 10)], settings={"skip_in_ci": False})
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND, env={"CI": "true"})
    expect(r, 3, problems=problems, label="CI, skip_in_ci: false")
    return done(ctx, problems)


def _training_qf_model_skip(ctx):
    """In a training installation a quick-flow cycle (`spec-plan.md`, no `plan.md`) runs only the `command`
    instances of `validate_scan`: an `mcp` instance is `SKIPPED` without a model call (no `exit 3`); the same
    instance in a full-flow cycle (`plan.md`) still asks for the call."""
    from .t0scripts import _ta_tools
    problems = []
    tools = _ta_tools(ctx, True)
    for name, files, code in (("qf", ("spec-plan.md",), 0), ("full", ("spec-plan.md", "plan.md"), 3)):
        root, codes = _project(ctx, name=name)
        for f in files:
            (root / "specs" / "cycle-01-x" / f).write_text("# x\n", encoding="utf-8")
        _code(codes, "mcp", typ="mcp")
        _instance(root, "01-review", "mcp", run=[("validate_scan", 10)])
        full = dict(os.environ, **GIT_ENV)
        for k in CI_ENV_KEYS:
            full.pop(k, None)
        full["AS_PLUGIN_CODE_DIR"] = str(codes)
        r = ctx.run([sys.executable, str(tools / "plugin-run.py"), "--point", "validate_scan", "--round-dir", ROUND],
                    cwd=root, env=full, stdin_devnull=True, timeout=120)
        expect(r, code, *(("01-review (mcp, mcp): SKIPPED",) if code == 0 else ()), problems=problems,
               label=f"training, {name} cycle")
    return done(ctx, problems)


def _training_user_skip(ctx):
    """E5b — `plugin_items` of `training-round.py` does not take a `SKIPPED` instance with `user_decision` as failed."""
    import importlib.util
    problems = []
    spec = importlib.util.spec_from_file_location("_trr", SCRIPTS / "training-round.py")
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(SCRIPTS))
    spec.loader.exec_module(mod)
    rd = ctx.workdir / "round"
    d = rd / "plugins" / "validate_scan"
    d.mkdir(parents=True)
    (d / "plugin-run-summary.json").write_text(json.dumps({"point": "validate_scan", "results": [
        {"instance": "01-review", "status": "SKIPPED", "message": "skipped", "items": [],
         "user_decision": {"decision": "skip", "reason": "x", "status": "FAIL_FATAL", "message": "down"}}]}),
        encoding="utf-8")
    bad, items = mod.plugin_items(rd)
    if bad or items:
        problems.append(f"the `SKIPPED` with `user_decision` stands as failed: {bad} {items}")
    return done(ctx, problems)


ROADMAP_HEAD = "# Roadmap\n\n## Cycle 01 — x\n\n**Viselkedés:** y\n\n"
RM_FIELD = "**Források — a ciklus bemenete:**\n- 01-jira-read: AD-1 Epic — https://jira/AD-1\n\n"


def _src1_roadmap(ctx):
    """E6 — `SRC1` on the roadmap block: with a `cycle_open_sources` that ran, without the `Források` field of the
    cycle's block Must fix (`--temp-only`); with the field green; a field standing without a run is Must fix."""
    problems = []
    root = _src1_project(ctx, [])
    d = root / CYCLE / "plugins" / "cycle_open_sources" / "attempt-01" / "01-jira-read"
    d.mkdir(parents=True)
    (d / "result.json").write_text(json.dumps({"contract": 1, "status": "PASS", "message": "x"}), encoding="utf-8")
    rm = root / "specs" / "roadmap.md"
    rm.write_text(ROADMAP_HEAD + "## Cycle 02 — z\n\n" + RM_FIELD, encoding="utf-8")
    expect(_src1(ctx, root), 1, "SRC1", "01-jira-read", "roadmap.md", problems=problems, label="without the field")
    rm.write_text(ROADMAP_HEAD + RM_FIELD, encoding="utf-8")
    expect(_src1(ctx, root), 0, problems=problems, label="with the field")
    import shutil
    shutil.rmtree(root / CYCLE / "plugins")
    expect(_src1(ctx, root), 1, "SRC1", "cycle_open_sources", problems=problems, label="field without a run")
    return done(ctx, problems)


def _src1_implement(ctx):
    """E6 — `SRC1` in the gate of `07`: with an `implement_sources` that ran, without the `Források` subsection of
    `check-log.md` a failure, with the instance's row all right; without a run there is nothing to measure."""
    import importlib.util
    problems = []
    sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location("_vgc", SCRIPTS / "validate-gate-check.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    class Rep:
        def __init__(self):
            self.bad_msgs, self.ok_msgs = [], []

        def bad(self, m):
            self.bad_msgs.append(m)

        def ok(self, m):
            self.ok_msgs.append(m)

        def info(self, m):
            pass

    cyc = ctx.workdir / CYCLE
    (cyc / "test-report" / "implement").mkdir(parents=True)
    log = cyc / "test-report" / "implement" / "check-log.md"
    rep = Rep()
    mod.check_implement_sources(cyc, rep, "close")
    if rep.bad_msgs:
        problems.append(f"a failure even without a run: {rep.bad_msgs}")
    d = cyc / "plugins" / "implement_sources" / "attempt-01" / "01-kb"
    d.mkdir(parents=True)
    (d / "result.json").write_text(json.dumps({"contract": 1, "status": "PASS", "message": "x"}), encoding="utf-8")
    rep = Rep()
    mod.check_implement_sources(cyc, rep, "close")
    if not rep.bad_msgs or "01-kb" not in rep.bad_msgs[0]:
        problems.append(f"without the log there is no SRC1 failure: {rep.bad_msgs}")
    log.write_text("# check-log\n\n## Források — kódolási szabályok\n\n- 01-kb: Coding standard — https://wiki/cs\n",
                   encoding="utf-8")
    rep = Rep()
    mod.check_implement_sources(cyc, rep, "close")
    if rep.bad_msgs or not rep.ok_msgs:
        problems.append(f"a failure even with the instance's row: {rep.bad_msgs}")
    return done(ctx, problems)


def _cycle_sources_reader(ctx):
    """E6 — the reader of `cycle-sources.md` (`doc_parsers.cycle_sources`): the two tables with Hungarian and English headers,
    the role with a language-independent key, the placeholder row left out; missing file → None; the template of `01` (hu, en)
    gives empty tables."""
    sys.path.insert(0, str(SCRIPTS))
    import doc_parsers as dp
    problems = []
    hu = ("# cycle 03 — források\n\n## Jira-jegyek\n\n| kulcs | típus | cím | szerep |\n|---|---|---|---|\n"
          "| `AD-1` | Epic | Login | fő |\n| AD-2 | Story | Form | gyerek |\n| <kulcs> | | | |\n\n"
          "## Megadott oldalak\n\n| URL | cím | mire való | fázis |\n|---|---|---|---|\n"
          "| https://x.atlassian.net/wiki/spaces/KB/pages/1 | Coding standard | tervezési szabály | 02 |\n")
    en = ("# cycle 03 — sources\n\n## Jira issues\n\n| key | type | title | role |\n|---|---|---|---|\n"
          "| AD-7 | Story | Export | given |\n\n## Given pages\n\n| URL | title | purpose | phase |\n|---|---|---|---|\n")
    got = dp.cycle_sources(hu)
    if [(r["key"], r["role"]) for r in got["jira"]] != [("AD-1", "main"), ("AD-2", "child")]:
        problems.append(f"hu Jira table: {got['jira']}")
    if [(r["url"], r["phase"]) for r in got["pages"]] != [("https://x.atlassian.net/wiki/spaces/KB/pages/1", "02")]:
        problems.append(f"hu page table: {got['pages']}")
    got = dp.cycle_sources(en)
    if [(r["key"], r["role"]) for r in got["jira"]] != [("AD-7", "given")] or got["pages"]:
        problems.append(f"en: {got}")
    c = ctx.workdir / "specs" / "cycle-03-x"
    c.mkdir(parents=True)
    if dp.cycle_sources(c) is not None:
        problems.append("not None for a missing file")
    (c / "cycle-sources.md").write_text(hu, encoding="utf-8")
    if len((dp.cycle_sources(c) or {}).get("jira") or []) != 2:
        problems.append("it does not read with the folder's path")
    for lang in ("hu", "en"):
        text = (SCRIPTS.parent / "lang" / lang / "01-add-cycles.md").read_text(encoding="utf-8")
        tpl = text.split("<!-- ANCHOR:cycle-sources-sablon -->", 1)[-1].split("<!-- ANCHOR:", 1)[0]
        if dp.cycle_sources(tpl) != {"jira": [], "pages": []}:
            problems.append(f"{lang}: the template does not give empty tables")
    return done(ctx, problems)


def _reference_pointers(ctx):
    """E7 — the two new reference rows of `conventions.md`: `knowledge_base_pointer` and
    `confluence_publish_target` give the pointer (hu and en label), with `nincs` / `none` / `undecided` / `—` /
    a placeholder None; the template (hu, en) and the interview of `00` (hu, en) contain the two rows."""
    sys.path.insert(0, str(SCRIPTS))
    import doc_parsers as dp
    problems = []
    kb = "https://alespec-edu.atlassian.net/wiki/spaces/companykno/overview?homepageId=1769649"
    target = "https://alespec-edu.atlassian.net/wiki/spaces/dtdemo/folder/4325642"
    hu = (f"# K\n\n## Projekt referenciák\n\n- **LLD (Low Level Design):** docs/lld.md\n"
          f"- **Céges tudásbázis:** {kb} — kódolási standardok\n"
          f"- **Generált dokumentumok a Confluence-ben:** <{target}> — a doc-sync célja\n")
    # it looks for the section title in the installed language (the source tree is Hungarian, as for `lld_pointer`): so it
    # measures the English labels under the Hungarian title
    en = (f"# C\n\n## Projekt referenciák\n\n- **Company knowledge base:** `{kb}` — standards\n"
          f"- **Generated docs in Confluence:** {target}\n")
    for label, text in (("hu", hu), ("en", en)):
        if dp.knowledge_base_pointer(text) != kb or dp.confluence_publish_target(text) != target:
            problems.append(f"{label}: {dp.knowledge_base_pointer(text)!r}, {dp.confluence_publish_target(text)!r}")
    for value in ("nincs — még nincs tudásbázis", "none — not yet", "undecided", "—", "_(egy URL)_", ""):
        text = f"# K\n\n## Projekt referenciák\n\n- **Céges tudásbázis:** {value}\n- **Generált dokumentumok a Confluence-ben:** {value}\n"
        if dp.knowledge_base_pointer(text) is not None or dp.confluence_publish_target(text) is not None:
            problems.append(f"not None with `{value}`")
    if dp.knowledge_base_pointer("# K\n\n## Projekt referenciák\n\n- **LLD:** x\n") is not None:
        problems.append("not None for a missing row")
    root = SCRIPTS.parent
    for rel, needles in (("lang/hu/00-project-setup.md", ("**Céges tudásbázis:**", "**Generált dokumentumok a Confluence-ben:**")),
                         ("lang/en/00-project-setup.md", ("**Company knowledge base:**", "**Generated docs in Confluence:**")),
                         # the reference questions are asked by the setup engine (the `00` skill is a thin relay)
                         ("scripts/setup-engine.py", ("Céges tudásbázis", "Generált dokumentumok a Confluence-ben",
                                                      "Company knowledge base", "Generated docs in Confluence"))):
        text = (root / rel).read_text(encoding="utf-8")
        for n in needles:
            if n not in text:
                problems.append(f"{rel}: {n} is not in it")
    return done(ctx, problems)


def _secret_identifier(ctx):
    """`/as-project-setup` asks the identifier of the secret and parameter names for every plugin
    (`<IDENTIFIER>_<NAME>`, without a sequence number): the `00` skill (hu, en) states it, the plugins'
    `setup.json` does not suggest a numbered name, and every `*_env` setting of theirs is a `secret-name` question (the common
    identifier question runs on these)."""
    problems = []
    root = SCRIPTS.parent
    # the identifier question is asked by `./alespec plugin setup`, for every plugin (no longer by the `00` skill)
    keys = json.loads((root / "lang" / "status-keys.json").read_text(encoding="utf-8"))
    for lang in ("hu", "en"):
        if not all(keys[lang]["ui"].get(k) for k in ("plc_ident_label", "plc_ident_help")):
            problems.append(f"status-keys {lang}: the identifier question is not in it")
    if "identifier" not in (root / "scripts" / "alespec_plugin_cli.py").read_text(encoding="utf-8"):
        problems.append("alespec_plugin_cli.py: does not ask for the identifier")
    schemas = sorted((root / "plugins").glob("*/setup.json"))
    if len(schemas) != len(list((root / "plugins").glob("*/plugin.json"))):
        problems.append("not every factory plugin has a `setup.json`")
    for sp in schemas:
        schema = json.loads(sp.read_text(encoding="utf-8"))
        settings = json.loads((sp.parent / "plugin.json").read_text(encoding="utf-8"))["defaults"]["plugin_settings"]
        secret_qs = {q["id"]: q for q in schema["questions"] if q["type"] == "secret-name"}
        for q in secret_qs.values():
            if re.search(r"\d", q.get("suffix", "")):
                problems.append(f"{sp.parent.name}: numbered secret-name suffix: {q['suffix']}")
        for key in settings:
            if key.endswith("_env") and key not in secret_qs:
                problems.append(f"{sp.parent.name}: `{key}` is not a `secret-name` question")
        for lang in ("hu", "en"):
            text = (sp.parent / "lang" / lang / "setup.json").read_text(encoding="utf-8")
            if re.search(r"<NN>_|_<NN>|\b[A-Z][A-Z_]*_\d\d_[A-Z]", text):
                problems.append(f"{sp.parent.name} ({lang}): numbered secret-name suggestion")
    return done(ctx, problems)


CASES = [
    ("plugin-run/validate-scan-fixable", _scan_fixable),
    ("plugin-run/missed-point", _missed_point),
    ("plugin-run/edge-anchors-stop", _edges_stop),
    ("plugin-run/teardown-once", _teardown_once),
    ("plugin-run/invalid-answers", _invalid_answers),
    ("plugin-run/mixed-resume", _mixed_resume),
    ("plugin-run/no-model", _no_model),
    ("plugin-run/preflight-secrets", _preflight),
    ("plugin-run/catalog-and-tree", _catalog),
    ("plugin-run/settings-defaults", _settings_defaults),
    ("plugin-loader/selftest", _selftest),
    ("plugin-run/points-folders", _points_folders),
    ("plugin-run/implement-check-attempts", _implement_attempts),
    ("plugin-run/review-runs", _review_runs),
    ("plugin-run/deploy-attempts", _deploy_attempts),
    ("plugin-run/phase-calls", _phase_calls),
    ("plugin-run/input-fields", _input_fields),
    ("plugin-run/check-secret-placeholder", _check_secret_placeholder),
    ("plugin-run/source-point-fail-exit1", _src_fail_exit1),
    ("plugin-run/source-point-only-retry", _src_only_retry),
    ("plugin-run/source-point-reentry-latest", _src_reentry_latest),
    ("plugin-run/source-point-restart-after-stop", _src_restart_after_stop),
    ("plugin-run/source-point-attempts", _src_attempts),
    ("analyze-gate-check/src1-missing-section", _src1_missing_section),
    ("analyze-gate-check/src1-instance-missing", _src1_instance_missing),
    ("analyze-gate-check/src1-no-source-line-ok", _src1_no_source_line_ok),
    ("analyze-gate-check/src1-no-instance-no-section", _src1_no_instance_no_section),
    ("analyze-gate-check/src1-section-without-run", _src1_section_without_run),
    ("analyze-gate-check/src1-two-instances-retry", _src1_two_instances_retry),
    ("plugin-run/source-point-new-anchors", _src_new_anchors),
    ("plugin-run/source-point-project-setup", _src_setup_point),
    ("plugin-run/question-point-brainstorm", _question_point),
    ("plugin-run/secret-identifier", _secret_identifier),
    ("plugin-run/warnings", _warnings),
    ("plugin-run/on-fatal-ask", _on_fatal_ask),
    ("plugin-run/skip-in-ci-model", _skip_in_ci_model),
    ("plugin-run/training-quick-flow-model-skip", _training_qf_model_skip),
    ("training-round/user-decision-skip", _training_user_skip),
    ("analyze-gate-check/src1-roadmap", _src1_roadmap),
    ("validate-gate-check/src1-implement-sources", _src1_implement),    ("doc-parsers/cycle-sources", _cycle_sources_reader),    ("doc-parsers/reference-pointers", _reference_pointers),
]
