"""T0/scripts — a plugin-modell: a pont-futtató (`plugin-run.py`), a betöltő (`plugin_loader.py`)
és a gyors statikus ellenőrzések (`static-checks.py`), token nélkül.

A próba-kódok egy ideiglenes plugin-mappában állnak (`AS_PLUGIN_CODE_DIR`), a példányok a
próba-projekt `.alespec-plugins/<NN>-<név>/config.json`-jában. A próba-kód (`probe`) a
viselkedését a példány `plugin_settings`-éből veszi: `status`, `items`, `instructions`,
`reports`, `sleep`, `raw` (a `result.json` szó szerint), `secret_env`, `echo_secret`,
`read_prev` (egy korábbi példány `result.json`-ja), `need` (egy alapérték nélküli mező).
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
           instructions=s.get("instructions"))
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


def _instance(root, name, code, run=(), teardown=(), settings=None, enabled=True, timeout=None):
    d = root / ".alespec-plugins" / name
    d.mkdir(parents=True, exist_ok=True)
    cfg = {"plugin": code, "enabled": enabled,
           "run": [{"point": p, "priority": pr} for p, pr in run],
           "teardown": [{"point": p, "priority": pr} for p, pr in teardown],
           "plugin_settings": settings or {}}
    if timeout:
        cfg["timeout"] = timeout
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


# ── a validate pontjai ──────────────────────────────────────────────────────────

def _scan_fixable(ctx):
    """E1 — `FAIL_FIXABLE` a `validate_scan`-en: `exit 1`, a tétel `failure-counter` sora
    (`<példány>: <id>`), az `instructions` szó szerint; háromszor ugyanaz a tétel → a
    `failure-counter.py` a hurkot megállítja."""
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
        problems.append(f"a harmadik ugyanolyan tétel után a számláló nem állt meg: rc={last and last.returncode} "
                        f"— {(last.stdout + last.stderr)[-300:] if last else ''}")
    return done(ctx, problems)


def _edges_stop(ctx):
    """E2 — a `before_validate` és az `after_validate` `FAIL_*`-ja megállás (`exit 2`); a
    megállás-ágon (`--stopped`) csak figyelmeztetés; a 09-es `after` pont is csak figyelmeztet."""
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
    """E2b, E11 — a takarítás a `run` pluginok után, egyszer, a `teardown/` almappába; a kész
    pont újrahívása nem futtat újra; a `FAIL_FATAL` takarítás csak figyelmeztet; a lezárás
    (`roadmap-close.py`) és az átszámozás (`cycle-renumber.py`) plugint nem hív."""
    problems = []
    root, codes = _project(ctx)
    _instance(root, "01-sonar", "probe", run=[("after_validate", 10)], teardown=[("after_validate", 10)],
              settings={"teardown_status": "FAIL_FATAL"})
    _instance(root, "02-notify", "probe", run=[("after_validate", 20)],
              settings={"read_prev": f"{ROUND}/plugins/after_validate/01-sonar/result.json"})
    r = _run(ctx, root, codes, "--point", "after_validate", "--round-dir", ROUND)
    expect(r, 0, "[teardown]", "figyelmeztetés", "prev=PASS", problems=problems, label="after_validate")
    r = _run(ctx, root, codes, "--point", "after_validate", "--round-dir", ROUND)
    expect(r, 0, "már lefutott", problems=problems, label="újrahívás")
    log = _log(root)
    want = [f"01-sonar run after_validate {ROUND}/plugins/after_validate/01-sonar",
            f"02-notify run after_validate {ROUND}/plugins/after_validate/02-notify",
            f"01-sonar teardown after_validate {ROUND}/plugins/after_validate/01-sonar/teardown"]
    if log != want:
        problems.append(f"a futások sorrendje / helye: {log}")
    for name in ("roadmap-close.py", "cycle-renumber.py"):
        text = (SCRIPTS / name).read_text(encoding="utf-8")
        if "plugin-run" in text or "static-checks" in text or "forget" in text:
            problems.append(f"{name}: plugint hív")
    return done(ctx, problems)


def _invalid_answers(ctx):
    """E3 — az érvénytelen válasz `FAIL_FATAL`, a hiba megnevezésével; az időtúllépés is."""
    problems = []
    cases = [
        ("hiányzó fájl", {"raw": None, "status": "PASS", "nofile": True}, "nem írt választ"),
        ("hibás JSON", {"raw": "{nem json"}, "nem olvasható JSON"),
        ("message nélkül", {"raw": json.dumps({"contract": 1, "status": "PASS"})}, "message"),
        ("PASS tétellel", {"raw": json.dumps({"contract": 1, "status": "PASS", "message": "x",
                                               "items": [{"id": "a", "text": "b"}]})}, "nem hozhat tételt"),
        ("FIXABLE tétel nélkül", {"raw": json.dumps({"contract": 1, "status": "FAIL_FIXABLE", "message": "x"})},
         "tétel nélkül"),
        ("ismeretlen státusz", {"raw": json.dumps({"contract": 1, "status": "OK", "message": "x"})},
         "ismeretlen státusz"),
        ("riport kívül", {"raw": json.dumps({"contract": 1, "status": "PASS", "message": "x",
                                              "reports": ["../../x.md"]})}, "kívül mutat"),
        ("id nélküli tétel", {"raw": json.dumps({"contract": 1, "status": "FAIL_FATAL", "message": "x",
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
    expect(r, 2, "FAIL_FATAL", "időtúllépés (1 s)", problems=problems, label="időtúllépés")
    return done(ctx, problems)


def _mixed_resume(ctx):
    """E14, E19 — vegyes pont (`command` 10, `agent` 20, `command` 30): a futtató a 10-est
    futtatja, a 20-asnál hívást kér (`exit 3`, az alágens neve, a diff és a változott fájlok
    előre megírva); újrahívás `--resume` nélkül ugyanazt kéri; `--resume` után a 30-assal
    folytat; a `subagent` nélküli `agent` példány `FAIL_FATAL`."""
    problems = []
    root, codes = _project(ctx)
    _code(codes, "agent", typ="agent")
    _instance(root, "01-a", "probe", run=[("validate_scan", 10)])
    _instance(root, "02-acc", "agent", run=[("validate_scan", 20)], settings={"subagent": "high"})
    _instance(root, "03-c", "probe", run=[("validate_scan", 30)])
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 3, "HÍVÁS KELL", "as-plugin-agent-high", "--resume", problems=problems, label="első futás")
    out = root / ROUND / "plugins/validate_scan/02-acc"
    if not (out / "input/diff.patch").is_file() or "print(2)" not in (out / "input/diff.patch").read_text():
        problems.append("az `input/diff.patch` hiányzik vagy nem a ciklus diffje")
    if (out / "input/changed-files.txt").read_text().strip() != "app.py":
        problems.append("az `input/changed-files.txt` nem a változott fájlok listája")
    if [ln.split()[0] for ln in _log(root)] != ["01-a"]:
        problems.append(f"a hívás előtt csak a 10-es futhat: {_log(root)}")
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 3, "HÍVÁS KELL", problems=problems, label="megszakadás után")
    (out / "result.json").write_text(json.dumps({"contract": 1, "status": "PASS", "message": "criteria met"}),
                                     encoding="utf-8")
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND, "--resume")
    expect(r, 0, "02-acc (agent, agent): PASS — criteria met", problems=problems, label="--resume")
    if [ln.split()[0] for ln in _log(root)] != ["01-a", "03-c"]:
        problems.append(f"a sorrend a --resume után: {_log(root)}")
    root2, codes2 = _project(ctx, "nosub")
    _code(codes2, "agent", typ="agent")
    _instance(root2, "01-acc", "agent", run=[("validate_scan", 10)])
    r = _run(ctx, root2, codes2, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 2, "subagent", problems=problems, label="subagent nélkül")
    return done(ctx, problems)


def _no_model(ctx):
    """E15 — `--no-model`: az `after_merge`-en a `command` fut, az `agent` `SKIPPED` („no model in
    this context”), a pont nem áll meg."""
    problems = []
    root, codes = _project(ctx)
    _code(codes, "agent", typ="agent")
    _instance(root, "01-hook", "probe", run=[("after_merge", 10)])
    _instance(root, "02-acc", "agent", run=[("after_merge", 20)], settings={"subagent": "low"})
    r = _run(ctx, root, codes, "--point", "after_merge", "--cycle-dir", "specs/cycle-01-x", "--no-model")
    expect(r, 0, "01-hook (probe, command): PASS", "02-acc (agent, agent): SKIPPED — no model in this context",
           problems=problems, label="--no-model")
    if not (root / "specs/cycle-01-x/test-report/merge/plugins/01-hook/result.json").is_file():
        problems.append("az `after_merge` out_dir-je nem a `test-report/merge/plugins/<példány>/`")
    return done(ctx, problems)


def _preflight(ctx):
    """E18, E13 — `--preflight`: a hiányzó titok a névvel és a teendővel megáll; meglévő titokkal
    tovább; az `agent` példány kimarad; a válasz a titok értékét maszkolja."""
    problems = []
    root, codes = _project(ctx)
    _code(codes, "agent", typ="agent")
    _instance(root, "02-jira-comment", "probe", run=[("after_merge", 10)],
              settings={"secret_env": "JIRA_COMMENT_02_TOKEN"})
    _instance(root, "03-acc", "agent", run=[("validate_scan", 10)], settings={"subagent": "low"})
    r = _run(ctx, root, codes, "--preflight")
    expect(r, 2, "JIRA_COMMENT_02_TOKEN", ".alespec-secrets/", "kimarad", problems=problems, label="hiányzó titok")
    (root / ".alespec-secrets").mkdir()
    (root / ".alespec-secrets" / "jira.env").write_text("JIRA_COMMENT_02_TOKEN=s3cr3t-value\n", encoding="utf-8")
    r = _run(ctx, root, codes, "--preflight")
    expect(r, 0, "előellenőrzése rendben", problems=problems, label="meglévő titok")
    _instance(root, "04-echo", "probe", run=[("validate_scan", 20)], settings={"echo_secret": "JIRA_COMMENT_02_TOKEN",
                                                                              "reports": ["r.md"]})
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND, "--no-model")
    out = root / ROUND / "plugins/validate_scan/04-echo"
    text = (out / "result.json").read_text(encoding="utf-8") + (out / "r.md").read_text(encoding="utf-8") + r.stdout
    if "s3cr3t-value" in text or "token=***" not in text:
        problems.append("a titok értéke nincs maszkolva a válaszban / a riportban")
    return done(ctx, problems)


def _catalog(ctx):
    """E24, E5c, E5d, E17 — ismeretlen pont: a példány `FAIL_FATAL` a javasolt névvel, a
    `--preflight` megáll; még nem megvalósított pont: figyelmeztetés, a példány többi pontja
    fut; kikapcsolt példány nem fut (a takarítása sem); hiányzó kód: `FAIL_FATAL` az
    `install-plugin` parancsával; rossz példánynév: hiba; a plugin-fa mindet jelöli."""
    problems = []
    root, codes = _project(ctx)
    _instance(root, "01-typo", "probe", run=[("validate_scan", 10)], teardown=[("after_validte", 10)])
    _instance(root, "02-later", "probe", run=[("validate_scan", 20), ("after_spec", 10)])
    _instance(root, "03-off", "probe", run=[("validate_scan", 30)], teardown=[("after_validate", 10)], enabled=False)
    _instance(root, "04-gone", "semgrep", run=[("validate_scan", 40)])
    _instance(root, "Rossz_Nev", "probe", run=[("validate_scan", 50)])
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 2, "01-typo (probe, command): FAIL_FATAL", "after_validate", "még nincs megvalósítva a pont: `after_spec`",
           "02-later (probe, command): PASS", "04-gone (semgrep, ?): FAIL_FATAL", "install-plugin.sh semgrep",
           problems=problems, label="validate_scan")
    if any(ln.startswith("03-off") for ln in _log(root)):
        problems.append("a kikapcsolt példány futott")
    r = _run(ctx, root, codes, "--point", "after_validate", "--round-dir", ROUND)
    if any(ln.startswith("03-off") for ln in _log(root)):
        problems.append("a kikapcsolt példány takarítása futott")
    r = _run(ctx, root, codes, "--preflight")
    expect(r, 2, "after_validte", problems=problems, label="--preflight")
    r = _run(ctx, root, codes, "list", script="plugin_loader.py")
    expect(r, 0, "hibás pont (after_validate?)", "kikapcsolva", "még nem fut", "a kód hiányzik: `semgrep`",
           "érvénytelen példánynév: `Rossz_Nev`", problems=problems, label="plugin-fa")
    r = _run(ctx, root, codes, "catalog", "--json", script="plugin_loader.py")
    names = [row["point"] for row in json.loads(r.stdout or "[]")]
    for doc in ("docs/hu/plugins.md", "docs/en/plugins.md"):
        p = Path(__file__).resolve().parents[2] / doc
        text = p.read_text(encoding="utf-8")
        m = re.search(r"```anchors\n(.*?)```", text, re.S)
        if not m:
            problems.append(f"{doc}: nincs ```anchors pont-ábra")
            continue
        missing = [n for n in names if n not in m.group(1)]
        if missing:
            problems.append(f"{doc}: a pont-ábrából hiányzik: {missing}")
    return done(ctx, problems)


def _settings_defaults(ctx):
    """E16 — a configban hiányzó mező a `defaults.plugin_settings`-ből (a config nem
    változik); alapérték nélküli új mező → `FAIL_FATAL` az `/as-project-setup <példány>`
    teendővel; `--check` a példányra."""
    problems = []
    root, codes = _project(ctx)
    _code(codes, "probe", defaults={"plugin_settings": {"message": "from defaults"}})
    _instance(root, "01-p", "probe", run=[("validate_scan", 10)])
    before = (root / ".alespec-plugins/01-p/config.json").read_text(encoding="utf-8")
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 0, "PASS — from defaults", problems=problems, label="alapérték")
    if (root / ".alespec-plugins/01-p/config.json").read_text(encoding="utf-8") != before:
        problems.append("a config megváltozott")
    _code(codes, "probe", defaults={"plugin_settings": {"need": None}})
    r = _run(ctx, root, codes, "--check", "01-p")
    expect(r, 2, "FAIL_FATAL", "/as-project-setup 01-p", problems=problems, label="alapérték nélküli mező")
    return done(ctx, problems)


def _selftest(ctx):
    """E4 — a betöltő öntesztje: belső import → elutasítva a sorral; `contract: 0` → megnevezett
    hiba; a környezet miatti `FAIL_FATAL` → rendben, figyelmeztető sorral; `mcp` / `agent`: csak
    az alak; nyelvi mappa → hiba."""
    problems = []
    codes = ctx.workdir / "codes"
    bad = _code(codes, "bad", run="import secrets_env\nimport alespec_plugin as ap\nap.context().finish(ap.PASS, 'x')\n")
    old = _code(codes, "old", contract=0)
    env = _code(codes, "envfail", run="import alespec_plugin as ap\nc = ap.context()\n"
                                      "c.finish(ap.FAIL_FATAL, 'podman not found', instructions='install podman')\n")
    ok = _code(codes, "fine")
    ag = _code(codes, "ag", typ="agent")
    lang = _code(codes, "withlang")
    (lang / "lang").mkdir()
    cwd = ctx.workdir
    for d, rc, needles, label in ((bad, 2, ["secrets_env", "run.py:1"], "belső import"),
                                  (old, 2, ["`0`", "`1`"], "contract 0"),
                                  (env, 0, ["⚠", "podman not found", "install podman"], "környezeti FAIL_FATAL"),
                                  (ok, 0, ["PASS"], "rendben"),
                                  (ag, 0, ["az alak rendben"], "agent"),
                                  (lang, 2, ["nyelvi mappa"], "lang/")):
        r = _run(ctx, cwd, codes, "selftest", str(d), script="plugin_loader.py")
        expect(r, rc, *needles, problems=problems, label=label)
    return done(ctx, problems)


def _static_implement_only(ctx):
    """E23 — a `static-checks.py` csak az `implement` sorokat futtatja; a `plugin:` sor hiba, a
    `validate` sor figyelmeztetés; plugin-ága nincs (`--check`, `--teardown`, `--forget-cycle`
    ismeretlen kapcsoló)."""
    problems = []
    root = ctx.workdir / "st"
    root.mkdir()
    table = ("# K\n\n## Statikus és biztonsági ellenőrzések\n\n| Ellenőrzés | Parancs | Bukás | Fázis |\n"
             "|---|---|---|---|\n| lint | `echo lint` | kilépő kód ≠ 0 | implement |\n"
             "| audit | `exit 3` | kilépő kód ≠ 0 | validate |\n")
    (root / "conventions.md").write_text(table, encoding="utf-8")
    r = _run(ctx, root, ctx.workdir, "--round-dir", "r", script="static-checks.py")
    expect(r, 0, "lint", "a `validate` fázisú sor nem fut: audit", problems=problems, label="implement")
    (root / "conventions.md").write_text(table + "| sonar | `x` | `plugin: sonar` | validate |\n", encoding="utf-8")
    r = _run(ctx, root, ctx.workdir, "--round-dir", "r", script="static-checks.py")
    expect(r, 2, "`plugin:` sor", problems=problems, label="plugin: sor")
    for flag in ("--check", "--teardown", "--forget-cycle"):
        r = _run(ctx, root, ctx.workdir, "--round-dir", "r", flag, script="static-checks.py")
        if r.returncode != 2 or "unrecognized" not in (r.stderr + r.stdout):
            problems.append(f"{flag}: a kapcsoló még létezik (rc={r.returncode})")
    return done(ctx, problems)


CASES = [
    ("plugin-run/validate-scan-fixable", _scan_fixable),
    ("plugin-run/edge-anchors-stop", _edges_stop),
    ("plugin-run/teardown-once", _teardown_once),
    ("plugin-run/invalid-answers", _invalid_answers),
    ("plugin-run/mixed-resume", _mixed_resume),
    ("plugin-run/no-model", _no_model),
    ("plugin-run/preflight-secrets", _preflight),
    ("plugin-run/catalog-and-tree", _catalog),
    ("plugin-run/settings-defaults", _settings_defaults),
    ("plugin-loader/selftest", _selftest),
    ("static-checks/implement-only", _static_implement_only),
]
