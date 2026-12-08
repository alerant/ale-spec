"""T0/scripts — a plugin-modell: a pont-futtató (`plugin-run.py`) és a betöltő (`plugin_loader.py`),
token nélkül.

A próba-kódok egy ideiglenes plugin-mappában állnak (`AS_PLUGIN_CODE_DIR`), a példányok a
próba-projekt `.alespec-plugins/<NN>-<név>/config.json`-jában. A próba-kód (`probe`) a
viselkedését a példány `plugin_settings`-éből veszi: `status`, `items`, `instructions`,
`reports`, `sleep`, `raw` (a `result.json` szó szerint), `secret_env`, `echo_secret`,
`read_prev` (egy korábbi példány `result.json`-ja), `need` (egy alapérték nélküli mező),
`warnings` (a válasz nem kötelező `warnings` mezője).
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
    d = root / ".alespec-plugins" / name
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
        if "plugin-run" in text or "forget" in text:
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
    if not (root / "specs/cycle-01-x/test-report/merge/plugins/after_merge/01-hook/result.json").is_file():
        problems.append("az `after_merge` out_dir-je nem a `test-report/merge/plugins/after_merge/<példány>/`")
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
    `--preflight` megáll; minden katalógusbeli pont fut (a „még nincs megvalósítva”
    figyelmeztetés nem jön elő, a `catalog` mind a 39 pontot ✓-gal mutatja); kikapcsolt példány
    nem fut (a takarítása sem); hiányzó kód: `FAIL_FATAL` az `install-plugin` parancsával; rossz
    példánynév: hiba; a plugin-fa mindet jelöli."""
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
        problems.append("egy katalógusbeli pontra (`after_spec`) még jön a „nincs megvalósítva” figyelmeztetés")
    if any(ln.startswith("03-off") for ln in _log(root)):
        problems.append("a kikapcsolt példány futott")
    r = _run(ctx, root, codes, "--point", "after_validate", "--round-dir", ROUND)
    if any(ln.startswith("03-off") for ln in _log(root)):
        problems.append("a kikapcsolt példány takarítása futott")
    r = _run(ctx, root, codes, "--preflight")
    expect(r, 2, "after_validte", problems=problems, label="--preflight")
    r = _run(ctx, root, codes, "list", script="plugin_loader.py")
    expect(r, 0, "hibás pont (after_validate?)", "kikapcsolva", "a kód hiányzik: `semgrep`",
           "érvénytelen példánynév: `Rossz_Nev`", problems=problems, label="plugin-fa")
    if "még nem fut" in r.stdout:
        problems.append("a plugin-fa még „nem fut” jelölést mutat")
    # a fa alján a további gyári pluginok útja: az install-plugin lépései a projekt útjával
    if "TOVÁBBI GYÁRI PLUGINOK" not in r.stdout or f"install-plugin.sh --list --path {root.resolve().as_posix()}" not in r.stdout:
        problems.append("a plugin-fa alján nincs az install-plugin útmutatója a projekt útjával")
    r = _run(ctx, root, codes, "catalog", script="plugin_loader.py")
    rows = [ln.split("\t") for ln in r.stdout.splitlines() if ln.strip()]
    if len(rows) != 39 or any(len(row) != 3 or row[2] != "✓" for row in rows):
        problems.append(f"a `catalog`: nem mind a 39 pont ✓ ({len(rows)} sor)")
    for src in ("spec_sources", "plan_code_sources", "plan_test_sources"):
        if not any(len(row) == 3 and row[1] == src and row[2] == "✓" for row in rows):
            problems.append(f"a `catalog`-ban nincs (✓) `{src}`")
    r = _run(ctx, root, codes, "catalog", "--json", script="plugin_loader.py")
    names = [row["point"] for row in json.loads(r.stdout or "[]")]
    for doc in ("docs/hu/plugins.md", "docs/en/plugins.md"):
        p = Path(__file__).resolve().parents[2] / doc
        text = p.read_text(encoding="utf-8")
        missing = _anchor_map_missing(text, names)
        if missing is None:
            problems.append(f"{doc}: nincs pont-tábla az `anchor-map` horgony alatt")
        elif missing:
            problems.append(f"{doc}: a pont-táblából hiányzik: {missing}")
        elif names and _anchor_map_missing(text.replace(f"**`{names[-1]}`**", "**`x`**"), names) != [names[-1]]:
            problems.append(f"{doc}: a mérés nem veszi észre a pont-táblából hiányzó pontnevet")
    return done(ctx, problems)


def _anchor_map_missing(text, names):
    """A `<a id="anchor-map">` horgony utáni első táblából hiányzó pontnevek (félkövér kódként);
    None, ha nincs horgony vagy tábla."""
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
    (lang / "lang" / "hu").mkdir(parents=True)
    (lang / "lang" / "hu" / "notes.md").write_text("x\n", encoding="utf-8")
    cwd = ctx.workdir
    for d, rc, needles, label in ((bad, 2, ["secrets_env", "run.py:1"], "belső import"),
                                  (old, 2, ["`0`", "`1`"], "contract 0"),
                                  (env, 0, ["⚠", "podman not found", "install podman"], "környezeti FAIL_FATAL"),
                                  (ok, 0, ["PASS"], "rendben"),
                                  (ag, 0, ["az alak rendben"], "agent"),
                                  (lang, 2, ["nyelvi mappája", "notes.md"], "lang/")):
        r = _run(ctx, cwd, codes, "selftest", str(d), script="plugin_loader.py")
        expect(r, rc, *needles, problems=problems, label=label)
    return done(ctx, problems)


# ── a pontok (a teljes katalógus) ───────────────────────────────────────────────

CYCLE = "specs/cycle-01-x"
# a `--cycle-dir`-es, nem 09-es, nem review pontok: `<ciklus>/plugins/<pont>/<példány>/`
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
    """E2 — pontonként a mappa és a következmény: a 01–08. fázis pontjai `<ciklus>/plugins/<pont>/`
    alá, `FAIL_*` → megállás (`exit 2`), `--stopped` → figyelmeztetés; a 09-es pontok pontonként
    külön mappába (egy fázis második pontja nem kapja a „már lefutott” választ); az
    `analyze_scan` az `iter-NN/plugins/analyze_scan/`-ba, `FAIL_FIXABLE` → `exit 1`; a
    `small-change` `implement_check`-je a `test-runs/small-change/<UTC>/plugins/implement_check/`
    alá, ciklus-azonosító nélkül; a `01` és a `06` stage-listája a pont mappáját viszi; a megállással
    zárt pont és a `--stopped` futás utáni valódi zárás újra fut, a zöld pont nem."""
    problems = []
    root, codes = _project(ctx)
    _instance(root, "01-p", "probe", run=[(p, 10) for p in CYCLE_POINTS + tuple(NINE)])
    for point in CYCLE_POINTS:
        r = _run(ctx, root, codes, "--point", point, "--cycle-dir", CYCLE)
        expect(r, 0, f"rendben a pont: `{point}`", problems=problems, label=point)
        if not (root / CYCLE / "plugins" / point / "01-p" / "result.json").is_file():
            problems.append(f"{point}: a mappa nem a `<ciklus>/plugins/{point}/01-p/`")
    for point, phase in NINE.items():
        r = _run(ctx, root, codes, "--point", point, "--cycle-dir", CYCLE)
        expect(r, 0, f"rendben a pont: `{point}`", problems=problems, label=point)
        if "már lefutott" in r.stdout:
            problems.append(f"{point}: a fázis második pontja a „már lefutott” választ kapta")
        if not (root / CYCLE / "test-report" / phase / "plugins" / point / "01-p" / "result.json").is_file():
            problems.append(f"{point}: a mappa nem a `test-report/{phase}/plugins/{point}/01-p/`")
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
    expect(r, 2, "most újra fut", problems=problems, label="after_tasks a --stopped futás után")
    if len(_log(root2)) != n + 1:
        problems.append("a --stopped futás utáni valódi zárás nem futtatta újra a pontot")
    _instance(root2, "01-bad", "probe", run=[("before_spec", 10), ("doc_sync_scan", 10), ("before_deploy", 10),
                                            ("after_deploy", 10), ("after_tasks", 10)])
    r = _run(ctx, root2, codes2, "--point", "before_spec", "--cycle-dir", CYCLE)
    expect(r, 0, "most újra fut", "rendben a pont", problems=problems, label="before_spec a megállás és a teendő után")
    r = _run(ctx, root2, codes2, "--point", "before_spec", "--cycle-dir", CYCLE)
    expect(r, 0, "már lefutott", problems=problems, label="before_spec a zöld futás után")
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
        problems.append("az `analyze_scan` mappája nem az `iter-NN/plugins/analyze_scan/<példány>/`")
    inp = root2 / it / "plugins/analyze_scan/03-scan/input.json"
    if inp.is_file() and json.loads(inp.read_text(encoding="utf-8"))["cycle"]["id"] != "cycle-01":
        problems.append("az `analyze_scan` bemenetében nem a ciklus azonosítója áll")
    _instance(root2, "04-lint", "probe", run=[("implement_check", 10)])
    sc = "test-runs/small-change/20261128T120000Z"
    r = _run(ctx, root2, codes2, "--point", "implement_check", "--round-dir", sc, "--strict")
    expect(r, 0, "rendben a pont", problems=problems, label="small-change implement_check")
    inp = root2 / sc / "plugins/implement_check/attempt-01/04-lint/input.json"
    if not inp.is_file():
        problems.append("a `small-change` mappája nem a `test-runs/small-change/<UTC>/plugins/implement_check/attempt-01/<példány>/`")
    elif json.loads(inp.read_text(encoding="utf-8"))["cycle"]["id"] is not None:
        problems.append("a `small-change` bemenetében ciklus-azonosító áll")
    for phase, want in (("01", f"{CYCLE}/plugins"), ("06", f"{CYCLE}/plugins")):
        r = ctx.run([sys.executable, "-c", STAGE_PROBE, str(SCRIPTS), phase, CYCLE], cwd=root,
                    env=dict(os.environ, **GIT_ENV), stdin_devnull=True, timeout=60)
        staged = json.loads(r.stdout or "[]") if r.returncode == 0 else []
        if want not in staged:
            problems.append(f"a `{phase}` stage-listájában nincs a pont mappája: {staged} {r.stderr[-300:]}")
    return done(ctx, problems)


def _implement_attempts(ctx):
    """E3 — az `implement_check`: `FAIL_FIXABLE` → `exit 1`, az első futás `attempt-01/`;
    `--attempt 2 --only <példány>` új almappába, a többi példány nem fut újra; a `FAIL_FATAL`
    figyelmeztetés (`exit 0`), `--strict`-tel `exit 2`; az `--only` és az `--attempt` csak a
    saját pontjain."""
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
        problems.append("az első futás nem az `attempt-01/`-be került")
    _instance(root, "01-lint", "probe", run=[("implement_check", 10)])
    before = len(_log(root))
    r = _run(ctx, root, codes, "--point", "implement_check", "--round-dir", rd, "--attempt", "2", "--only", "01-lint")
    expect(r, 0, "rendben a pont", problems=problems, label="--attempt 2 --only")
    again = _log(root)[before:]
    if [ln.split()[0] for ln in again] != ["01-lint"] or "attempt-02/01-lint" not in again[0]:
        problems.append(f"a második kísérlet: {again}")
    _instance(root, "03-fatal", "probe", run=[("implement_check", 30)], settings={"status": "FAIL_FATAL"})
    r = _run(ctx, root, codes, "--point", "implement_check", "--round-dir", rd, "--attempt", "3")
    expect(r, 0, "03-fatal", "FAIL_FATAL", "a fázis lezárható", problems=problems, label="FAIL_FATAL figyelmeztetés")
    r = _run(ctx, root, codes, "--point", "implement_check", "--round-dir", rd, "--attempt", "4", "--strict")
    expect(r, 2, "MEGÁLLÁS", problems=problems, label="FAIL_FATAL --strict")
    _instance(root, "04-gate", "probe", run=[("before_spec", 10)])
    r = _run(ctx, root, codes, "--point", "before_spec", "--cycle-dir", CYCLE, "--only", "04-gate")
    expect(r, 2, "--only", problems=problems, label="--only nem javítható ponton")
    r = _run(ctx, root, codes, "--point", "before_spec", "--cycle-dir", CYCLE, "--attempt", "2")
    expect(r, 2, "--attempt", problems=problems, label="--attempt nem kísérletes ponton")
    return done(ctx, problems)


def _review_runs(ctx):
    """E14 — a `spec_review`: `FAIL_FIXABLE` → `exit 1` a `run-01/attempt-01/`-ben; a második
    hívás új `run-02/`-be; az `--attempt 2` a legutolsó futásban; a fázis elfogadott külső
    review-ja mellett a `FAIL_FIXABLE` → `exit 2` (új review-kör)."""
    problems = []
    root, codes = _project(ctx)
    _instance(root, "01-style", "probe", run=[("spec_review", 10)],
              settings={"status": "FAIL_FIXABLE", "items": [{"id": "S1", "text": "vague"}]})
    r = _run(ctx, root, codes, "--point", "spec_review", "--cycle-dir", CYCLE)
    expect(r, 1, 'fixable-item: "01-style: S1"', problems=problems, label="első futás")
    base = root / CYCLE / "plugins/spec_review"
    if not (base / "run-01/attempt-01/01-style/result.json").is_file():
        problems.append("az első futás nem a `run-01/attempt-01/`-be került")
    r = _run(ctx, root, codes, "--point", "spec_review", "--cycle-dir", CYCLE, "--attempt", "2", "--only", "01-style")
    if not (base / "run-01/attempt-02/01-style/result.json").is_file():
        problems.append("az `--attempt 2` nem a legutolsó futásban (`run-01/attempt-02/`) fut")
    r = _run(ctx, root, codes, "--point", "spec_review", "--cycle-dir", CYCLE)
    expect(r, 1, problems=problems, label="második minőségellenőrzés")
    if "már lefutott" in r.stdout or not (base / "run-02/attempt-01/01-style/result.json").is_file():
        problems.append("a második hívás nem új `run-02/`-be került")
    ext = root / CYCLE / "external-review"
    ext.mkdir(parents=True, exist_ok=True)
    (ext / "pr-1-spec.md").write_text(
        "# Külső review — PR #1 (spec)\n\n**Státusz:** Elfogadva\n**PR:** https://example.invalid/pr/1 (#1)\n"
        "**Tárgy:** spec\n**Célfázis:** 02\n**Review-ág:** `feature/cycle-01-x--review-02`\n"
        "**Átnézésre küldött commit:** `abc1234`\n**Előző PR:** —\n\nA piszkozat külső review-ja.\n",
        encoding="utf-8")
    r = _run(ctx, root, codes, "--point", "spec_review", "--cycle-dir", CYCLE)
    expect(r, 2, "/as-external-review-create", "MEGÁLLÁS", problems=problems, label="elfogadott review")
    return done(ctx, problems)


def _deploy_attempts(ctx):
    """E17 — a `before_deploy` / `after_deploy` telepítésenként: az első futás `attempt-01/`, az
    újrahívás ugyanazzal a számmal a rögzített eredményt adja, a `--attempt 2` új almappába fut,
    és újra futtatja a példányt."""
    problems = []
    root, codes = _project(ctx)
    _instance(root, "01-zap", "probe", run=[("before_deploy", 10), ("after_deploy", 10)])
    for point in ("before_deploy", "after_deploy"):
        base = root / CYCLE / "test-report/merge-deploy-test/plugins" / point
        r = _run(ctx, root, codes, "--point", point, "--cycle-dir", CYCLE)
        expect(r, 0, problems=problems, label=f"{point} első")
        r = _run(ctx, root, codes, "--point", point, "--cycle-dir", CYCLE)
        expect(r, 0, "már lefutott", problems=problems, label=f"{point} újrahívás")
        n = len(_log(root))
        r = _run(ctx, root, codes, "--point", point, "--cycle-dir", CYCLE, "--attempt", "2")
        expect(r, 0, problems=problems, label=f"{point} --attempt 2")
        if "már lefutott" in r.stdout or len(_log(root)) != n + 1:
            problems.append(f"{point}: a `--attempt 2` nem futtatta újra a példányt")
        for a in ("attempt-01", "attempt-02"):
            if not (base / a / "01-zap/result.json").is_file():
                problems.append(f"{point}: hiányzik a `{a}/01-zap/`")
    return done(ctx, problems)


# ── a pontok a telepített skillekben ────────────────────────────────────────────

SKILL_OF_PHASE = {"project_setup": "00-project-setup", "cycle_open": "01-add-cycles", "spec": "02-write-spec", "plan_code": "03a-write-code-plan",
                  "plan_test": "03b-write-test-plan", "tasks": "04-write-tasks", "analyze": "05-analyze",
                  "implement": "06-implement", "validate": "07-validate", "doc_sync": "08-doc-sync",
                  "merge_deploy_test": "09-merge-deploy-test", "create_pr": "09a-create-pr", "merge": "09b-merge",
                  "manual_test_plan": "manual-test-plan"}
CLOSE_HEAD = {"hu": "### Fázis-záró commit", "en": "### Phase-closing commit"}


def _phase_calls(ctx):
    """E7, E14, E15, E17 — a telepített fában (hu-hu, en-en): minden katalógusbeli pont hívása
    (`plugin-run.py --point <pont>`) a fázisa skilljében áll, az `after_` pontoknál a `--stopped`
    ág is; a 02 `after_spec`-je a fázis-záró commit előtt áll, és a külső review blokkjában nincs
    `after_` hívás; az `as-validate` és az `as-validate-quick-flow` nem hívja a deploy-pontokat; az
    `as-quick-flow` és az `as-small-change` csak az `implement_check`-et (és a validate-pontokat), a
    `small-change` `--strict`-tel; a 09-ben az `after_deploy` a 3/c után és a zöld hurok után is
    `--attempt`-tel, a `--deploy-skip` ág kimondja, hogy a két deploy-pont ott nem fut."""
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
            problems.append(f"{lang}: a telepítés bukott — {(res.stdout + res.stderr)[-300:]}")
            continue
        sk = lambda name: (root / ".claude" / "skills" / f"as-{name}" / "SKILL.md").read_text(encoding="utf-8")  # noqa: E731
        for phase, point in pl.POINTS:
            text = sk(SKILL_OF_PHASE[phase])
            if f"plugin-run.py --point {point}" not in text:
                problems.append(f"{lang}: `{point}` hívása nincs az `as-{SKILL_OF_PHASE[phase]}` skillben")
            # az `after_cycle_open`-nek és az `after_manual_test_plan`-nek nincs megállás-ága (előttük
            # nincs pont)
            if point.startswith("after_") and point not in ("after_cycle_open", "after_manual_test_plan") \
                    and "--stopped" not in text:
                problems.append(f"{lang}: az `as-{SKILL_OF_PHASE[phase]}` skillben nincs `--stopped` ág ({point})")
        spec = sk("02-write-spec")
        if spec.find("--point after_spec") < 0 or spec.find("--point after_spec") > spec.find(CLOSE_HEAD[lang]):
            problems.append(f"{lang}: a 02-ben az `after_spec` nem a fázis-záró commit előtt áll")
        er = root / ".claude" / "alespec-blocks" / "external-review-input.md"
        if er.is_file() and "plugin-run.py --point after_" in er.read_text(encoding="utf-8"):
            problems.append(f"{lang}: a külső review blokkja `after_` pontot hív")
        for name in ("07-validate", "validate-quick-flow"):
            text = sk(name)
            if "before_deploy" in text or "after_deploy" in text:
                problems.append(f"{lang}: az `as-{name}` deploy-pontot említ")
        allowed = {"implement_check", "before_validate", "validate_scan", "after_validate"}
        for name in ("quick-flow", "small-change"):
            found = set(re.findall(r"plugin-run\.py --point (\w+)", sk(name)))
            if not found or found - allowed:
                problems.append(f"{lang}: az `as-{name}` pontjai: {sorted(found)}")
        if "--point implement_check --strict" not in sk("small-change"):
            problems.append(f"{lang}: a small-change nem `--strict`-tel hívja az `implement_check`-et")
        nine = sk("09-merge-deploy-test")
        if nine.count("--point after_deploy --cycle-dir specs/cycle-NN-<cycle-name> --attempt <N>") < 2:
            problems.append(f"{lang}: a 09-ben az `after_deploy` nem fut a 3/c után és a zöld hurok után is")
        if nine.count("--point before_deploy --cycle-dir specs/cycle-NN-<cycle-name> --attempt <N>") != 1:
            problems.append(f"{lang}: a 09-ben a `before_deploy` hívása nem pontosan egy helyen áll")
        skip = "A kihagyott telepítésnél a `before_deploy` és az `after_deploy` nem fut" if lang == "hu" else \
            "On the skipped deployment `before_deploy` and `after_deploy` do not run"
        if skip not in nine:
            problems.append(f"{lang}: a 09 `--deploy-skip` ága nem mondja ki, hogy a deploy-pontok nem futnak")
    return done(ctx, problems)


# ── a bemenet ciklus-adatai ─────────────────────────────────────────────────────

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
    """E2 — a bemenet ciklus-adatai: a `cycle.round` mind a három validate-ponton (a kör számával
    és útjával); `--stopped` alatt `point.stopped: true`, nélküle nincs `stopped`; `plan.md`-vel a
    `cycle.scenarios` (azonosító, hatókör, név, DoD-ok, mezők, lépések) és a `cycle.test_cases`,
    nélküle egyik sincs; a `ts_scenarios` angol terven is a nyelvfüggetlen kulcsokat adja."""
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
            problems.append(f"{point}: a `cycle.round` {data['cycle'].get('round')!r}")
        if "stopped" in data["point"]:
            problems.append(f"{point}: `point.stopped` áll a valódi zárásban")
        if "scenarios" in data["cycle"] or "test_cases" in data["cycle"]:
            problems.append(f"{point}: `plan.md` nélkül `scenarios` / `test_cases` áll a bemenetben")
    (root / "specs/cycle-01-x/plan.md").write_text(PLAN_HU, encoding="utf-8")
    rd3 = "specs/cycle-01-x/test-report/validate/round-03"
    r = _run(ctx, root, codes, "--point", "after_validate", "--round-dir", rd3, "--stopped")
    expect(r, 0, problems=problems, label="after_validate --stopped")
    data = _result(root, f"{rd3}/plugins/after_validate/01-p/input.json")
    if data["point"].get("stopped") is not True:
        problems.append(f"--stopped: a `point` {data['point']!r}")
    sc = data["cycle"].get("scenarios") or []
    want1 = {"id": "TS-01", "scope": "remote", "name": "Bejelentkezés jó jelszóval", "dods": ["DoD-01", "DoD-02"],
             "what": "a helyes jelszóval a felhasználó tokent kap, a hibással nem",
             "prerequisite": "a stack fut, a `demo` felhasználó létezik", "cleanup": "nincs",
             "steps": [{"step": "bejelentkezés", "call": "`curl -s http://localhost:8080/login`",
                        "expected": "`200`, `token` mező"},
                       {"step": "hibás jelszó", "call": "`curl -s http://localhost:8080/login?bad`",
                        "expected": "`401`"}]}
    if len(sc) != 2 or sc[0] != want1:
        problems.append(f"a `cycle.scenarios`: {json.dumps(sc, ensure_ascii=False)[:600]}")
    elif sc[1]["scope"] is not None or sc[1]["name"] != "Kijelentkezés" or len(sc[1]["steps"]) != 1:
        problems.append(f"a `TS-02` (címke nélkül): {sc[1]!r}")
    tc = data["cycle"].get("test_cases")
    if tc != {"test_login_ok": ["TS-01"], "test_logout": ["TS-02"], "test_hash": ["TC-01"]}:
        problems.append(f"a `cycle.test_cases`: {tc!r}")
    r = _run(ctx, root, codes, "--point", "after_spec", "--cycle-dir", "specs/cycle-01-x")
    data = _result(root, "specs/cycle-01-x/plugins/after_spec/01-p/input.json")
    if "round" in data["cycle"] or len(data["cycle"].get("scenarios") or []) != 2:
        problems.append(f"after_spec: a `cycle` {sorted(data['cycle'])}")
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
        problems.append(f"az angol terv `ts_scenarios`-a: {r.stdout[:400]} {r.stderr[-300:]}")
    return done(ctx, problems)


# ── a forrás-pontok (`spec_sources`, `plan_code_sources`, `plan_test_sources`) ──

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
    """A forrás-pont bukása — `FAIL_FATAL` és `FAIL_FIXABLE` is — `exit 1` (a fázis kérdez), a bukott példány
    `source-failed:` sorban, és a következő lépés pontos parancsa (`SOURCE-RETRY: 1/3`, `--attempt 2 --only`)."""
    problems = []
    for status in ("FAIL_FATAL", "FAIL_FIXABLE"):
        root, codes = _src_project(ctx, status)
        r = _src_run(ctx, root, codes)
        expect(r, 1, 'source-failed: "01-confluence"', "SOURCE-RETRY: 1/3", "--attempt 2 --only 01-confluence",
               problems=problems, label=status)
        if 'source-failed: "02-wiki"' in r.stdout:
            problems.append(f"{status}: a zöld példány is bukottként áll")
        import shutil
        shutil.rmtree(root)
    return done(ctx, problems)


def _src_only_retry(ctx):
    """Az újrapróbálás: `--attempt 2 --only <példány>` csak a bukott példányt futtatja, az `attempt-02/`-be."""
    problems = []
    root, codes = _src_project(ctx)
    _src_run(ctx, root, codes)
    _instance(root, "01-confluence", "probe", run=[("spec_sources", 10)], settings={"reports": ["sources.md"]})
    before = len(_log(root))
    r = _src_run(ctx, root, codes, "--attempt", "2", "--only", "01-confluence")
    expect(r, 0, problems=problems, label="--attempt 2 --only")
    again = _log(root)[before:]
    if [ln.split()[0] for ln in again] != ["01-confluence"] or "attempt-02/01-confluence" not in again[0]:
        problems.append(f"a második kísérlet: {again}")
    return done(ctx, problems)


def _src_reentry_latest(ctx):
    """Az újrabelépés (kapcsoló nélküli hívás) a legutolsó kísérlet rögzített eredményét kapja — nem az
    `attempt-01/`-ét, és nem futtat újra."""
    problems = []
    root, codes = _src_project(ctx)
    _src_run(ctx, root, codes)
    _instance(root, "01-confluence", "probe", run=[("spec_sources", 10)], settings={"reports": ["sources.md"]})
    _src_run(ctx, root, codes, "--attempt", "2", "--only", "01-confluence")
    before = len(_log(root))
    r = _src_run(ctx, root, codes)
    expect(r, 0, "attempt-02", problems=problems, label="újrabelépés")
    if _log(root)[before:]:
        problems.append(f"az újrabelépés újra futtatott: {_log(root)[before:]}")
    return done(ctx, problems)


def _src_restart_after_stop(ctx):
    """A megállás: `--mark-stopped` a legutolsó kísérletet megállásként zárja (`exit 0`); a kapcsoló nélküli
    újrahívás új kísérletben (`attempt-02/`) újra futtatja a pontot, a kísérlet-számláló újraindul
    (`SOURCE-RETRY: 1/3`); a `--mark-stopped` más ponton hiba."""
    problems = []
    root, codes = _src_project(ctx)
    _src_run(ctx, root, codes)
    r = _src_run(ctx, root, codes, "--mark-stopped")
    expect(r, 0, "spec_sources", problems=problems, label="--mark-stopped")
    st = _result(root, f"{SRC_BASE}/attempt-01/plugin-run.json")
    if st.get("exit") != 2 or not st.get("marked_stopped"):
        problems.append(f"a megállás állapota: exit={st.get('exit')} marked={st.get('marked_stopped')}")
    before = len(_log(root))
    r = _src_run(ctx, root, codes)
    expect(r, 1, "SOURCE-RETRY: 1/3", "--attempt 3", problems=problems, label="újraindítás")
    again = _log(root)[before:]
    if len(again) != 2 or any("attempt-02/" not in ln for ln in again):
        problems.append(f"az újraindítás nem új kísérletben futott: {again}")
    r = _run(ctx, root, codes, "--point", "before_spec", "--cycle-dir", CYCLE, "--mark-stopped")
    expect(r, 2, "--mark-stopped", problems=problems, label="--mark-stopped nem forrás-ponton")
    return done(ctx, problems)


def _src_attempts(ctx):
    """A kísérletes mappa: `<ciklus>/plugins/spec_sources/attempt-NN/<példány>/` (a riport is ott); három
    bukott kísérlet után a kimenet kimondja, hogy a kísérletek elfogytak."""
    problems = []
    root, codes = _src_project(ctx)
    _src_run(ctx, root, codes)
    for name in ("01-confluence/result.json", "01-confluence/sources.md", "02-wiki/result.json"):
        if not (root / SRC_BASE / "attempt-01" / name).is_file():
            problems.append(f"hiányzik: attempt-01/{name}")
    _src_run(ctx, root, codes, "--attempt", "2", "--only", "01-confluence")
    r = _src_run(ctx, root, codes, "--attempt", "3", "--only", "01-confluence")
    expect(r, 1, "SOURCE-RETRY: 3/3", "elfogytak", problems=problems, label="a korlát")
    return done(ctx, problems)


def _check_secret_placeholder(ctx):
    """A `--check` a példány titok-neveinek (`plugin_settings` `*_env`) helyét elkészíti: a még sehol nem
    álló név üres sorként a `.alespec-secrets/local.env`-be kerül (a fájl létrejön, fejléc-megjegyzéssel),
    a kimenetben `🔑` sorral; újrahívásra nem duplikál; a környezetben álló vagy már kitöltött névhez nem
    nyúl; értéket nem ír."""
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
        problems.append(f"a local.env: {text!r}")
    if "🔑" not in r.stdout or "PROBE_SECRET_02_TOKEN=" not in r.stdout:
        problems.append(f"a kimenetben nincs a 🔑 sor: {r.stdout[-300:]}")
    f.write_text(text.replace("PROBE_SECRET_02_TOKEN=", "PROBE_SECRET_02_TOKEN=s3cr3t"), encoding="utf-8")
    r = _run(ctx, root, codes, "--check", "02-probe-secret", env={"FROM_ENV_02_URL": "https://x"})
    again = f.read_text(encoding="utf-8")
    if again.count("PROBE_SECRET_02_USER=") != 1 or "PROBE_SECRET_02_TOKEN=s3cr3t" not in again or "FROM_ENV" in again:
        problems.append(f"az újrahívás után: {again!r}")
    if "🔑" in r.stdout or "s3cr3t" in r.stdout + r.stderr:
        problems.append(f"az újrahívás kimenete: {r.stdout[-300:]}")
    return done(ctx, problems)


# ── SRC1 — a forrás-pont a dokumentumban (`analyze-gate-check.py`) ──────────────

SRC_SPEC = "# Spec\n\nx\n\n## Ideiglenes szerkezetek\n\nnincs ideiglenes szerkezet\n"


def _src1_project(ctx, runs, spec_extra=""):
    """`runs`: [(kísérlet, példány, státusz)] → `<ciklus>/plugins/spec_sources/attempt-NN/<példány>/result.json`."""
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
    """`SRC1`: `PASS` példány mellett a Források alszakasz nélkül Must fix; az alszakasszal zöld."""
    problems = []
    root = _src1_project(ctx, [(1, "01-confluence", "PASS")])
    expect(_src1(ctx, root), 1, "SRC1", "01-confluence", problems=problems, label="alszakasz nélkül")
    (root / CYCLE / "spec.md").write_text(SRC_SPEC + SRC1_SEC + "- 01-confluence: Számlázás — https://wiki/x\n",
                                          encoding="utf-8")
    expect(_src1(ctx, root), 0, "SRC1", problems=problems, label="alszakasszal")
    return done(ctx, problems)


def _src1_instance_missing(ctx):
    """`SRC1`: két futott példány, az alszakaszban csak az egyik sora → Must fix a másik nevével."""
    problems = []
    root = _src1_project(ctx, [(1, "01-confluence", "PASS"), (1, "02-wiki", "PASS")],
                         SRC1_SEC + "- 01-confluence: Számlázás — https://wiki/x\n")
    r = _src1(ctx, root)
    expect(r, 1, "02-wiki", problems=problems, label="hiányzó példány-sor")
    return done(ctx, problems)


def _src1_no_source_line_ok(ctx):
    """`SRC1`: a bukott (vagy `SKIPPED`) példány `nincs forrás — <ok>` sorral zöld."""
    problems = []
    root = _src1_project(ctx, [(1, "01-confluence", "FAIL_FATAL")],
                         SRC1_SEC + "- 01-confluence: nincs forrás — a szerver nem érhető el\n")
    expect(_src1(ctx, root), 0, problems=problems, label="nincs forrás")
    return done(ctx, problems)


def _src1_no_instance_no_section(ctx):
    """`SRC1`: futott példány nélkül az alszakasz nem kell (zöld); a `--paths-only` kimenete nem változik."""
    problems = []
    root = _src1_project(ctx, [])
    expect(_src1(ctx, root), 0, problems=problems, label="példány nélkül")
    r = _run(ctx, root, root, CYCLE, "--paths-only", script="analyze-gate-check.py")
    if "SRC1" in r.stdout + r.stderr:
        problems.append("a `--paths-only` kimenetében SRC1 áll")
    return done(ctx, problems)


def _src1_section_without_run(ctx):
    """`SRC1`: futott példány nélkül álló Források alszakasz Must fix (a forrás nem igazolható)."""
    problems = []
    root = _src1_project(ctx, [], SRC1_SEC + "- 01-confluence: Számlázás — https://wiki/x\n")
    expect(_src1(ctx, root), 1, "SRC1", problems=problems, label="alszakasz futás nélkül")
    return done(ctx, problems)


def _src1_two_instances_retry(ctx):
    """`SRC1`: az `attempt-01/` két példánya, az `attempt-02/`-ben csak az újrapróbált — a futott példányok
    halmaza mindkettő; mindkét sor kell."""
    problems = []
    root = _src1_project(ctx, [(1, "01-confluence", "FAIL_FATAL"), (1, "02-wiki", "PASS"), (2, "01-confluence", "PASS")],
                         SRC1_SEC + "- 01-confluence: Számlázás — https://wiki/x\n")
    expect(_src1(ctx, root), 1, "02-wiki", problems=problems, label="az újrapróbálás után")
    (root / CYCLE / "spec.md").write_text(SRC_SPEC + SRC1_SEC + "- 01-confluence: Számlázás — https://wiki/x\n"
                                          "- 02-wiki: Fogalomtár — https://wiki/y\n", encoding="utf-8")
    expect(_src1(ctx, root), 0, problems=problems, label="mindkét sorral")
    return done(ctx, problems)


def _missed_point(ctx):
    """Utólag bekötött példány: a futó ciklus már túl van a pontján (`after_plan_test` lefutott nélküle)
    → a `--check` egy `⚠` sorban kimondja, és kiírja a pótló parancsot (`--only`); a pótlás csak az új
    példányt futtatja, a korábbi eredmény marad; utána a `--check` már nem figyelmeztet, és a pont
    újrahívása `--only` nélkül a „már lefutott” válasz."""
    problems = []
    root, codes = _project(ctx, "missed")
    _instance(root, "01-early", "probe", run=[("after_plan_test", 10)])
    r = _run(ctx, root, codes, "--point", "after_plan_test", "--cycle-dir", CYCLE)
    expect(r, 0, problems=problems, label="a pont első futása")
    _instance(root, "02-late", "probe", run=[("after_plan_test", 20)])
    r = _run(ctx, root, codes, "--check", "02-late")
    want = f"--point after_plan_test --cycle-dir {CYCLE} --only 02-late"
    expect(r, 0, "02-late", "after_plan_test", want, problems=problems, label="a check figyelmeztet")
    r = _run(ctx, root, codes, "--point", "after_plan_test", "--cycle-dir", CYCLE, "--only", "02-late")
    expect(r, 0, "02-late", problems=problems, label="a pótlás")
    log = (root / ".probe-log").read_text(encoding="utf-8").splitlines()
    runs = [x.split()[0] for x in log if " run after_plan_test " in x]
    if runs != ["01-early", "02-late"]:
        problems.append(f"a pótlás nem csak az új példányt futtatta: {runs}")
    rec = json.loads((root / CYCLE / "plugins" / "after_plan_test" / "plugin-run.json").read_text(encoding="utf-8"))
    if {st["instance"] for st in rec.get("order", [])} != {"01-early", "02-late"} or len(rec.get("results", {})) != 2:
        problems.append(f"a pont rekordja nem őrizte meg a korábbi eredményt: {rec.get('order')} {rec.get('results')}")
    r = _run(ctx, root, codes, "--check", "02-late")
    if "--only 02-late" in r.stdout:
        problems.append("a pótlás után is figyelmeztet a check")
    r = _run(ctx, root, codes, "--point", "after_plan_test", "--cycle-dir", CYCLE)
    if len([x for x in (root / ".probe-log").read_text(encoding="utf-8").splitlines()
            if " run after_plan_test " in x]) != 2:
        problems.append("a pont újrahívása --only nélkül újra futtatott")
    return done(ctx, problems)



# ── list35: a két új forrás-pont, a `warnings`, az `on_fatal: ask`, a modellel futó `skip_in_ci` ──

def _src_new_anchors(ctx):
    """E5 — a `cycle_open_sources` (`01`) és az `implement_sources` (`06`) forrás-pont: a bukás `exit 1`
    (`source-failed:`, `SOURCE-RETRY: 1/3`), a mappa `<ciklus>/plugins/<pont>/attempt-01/<példány>/`."""
    problems = []
    for point in ("cycle_open_sources", "implement_sources"):
        root, codes = _project(ctx, name=f"new-{point}")
        _instance(root, "01-jira-read", "probe", run=[(point, 10)], settings={"status": "FAIL_FATAL"})
        _instance(root, "02-kb", "probe", run=[(point, 20)])
        r = _run(ctx, root, codes, "--point", point, "--cycle-dir", CYCLE)
        expect(r, 1, 'source-failed: "01-jira-read"', "SOURCE-RETRY: 1/3", "--attempt 2 --only 01-jira-read",
               problems=problems, label=point)
        if not (root / CYCLE / "plugins" / point / "attempt-01" / "02-kb" / "result.json").is_file():
            problems.append(f"{point}: a mappa nem `<ciklus>/plugins/{point}/attempt-01/<példány>/`")
        r = _run(ctx, root, codes, "--point", point, "--cycle-dir", CYCLE, "--mark-stopped")
        expect(r, 0, problems=problems, label=f"{point} --mark-stopped")
    return done(ctx, problems)


def _src_setup_point(ctx):
    """E14 — a ciklus nélküli `project_setup_sources` (a `/as-project-setup` második futása): `--cycle-dir`
    nélkül fut, a mappa `specs/project-setup/plugins/project_setup_sources/attempt-01/<példány>/`, a bemenetben
    nincs `cycle`, a pont fázisa `project_setup`; a bukás `exit 1` (`source-failed:`, a `SOURCE-RETRY` parancsa
    `--cycle-dir` nélkül), a `--mark-stopped` után a következő hívás új kísérlet, a sikeres futás `exit 0`."""
    problems = []
    point = "project_setup_sources"
    root, codes = _project(ctx, name="setup-point")
    _instance(root, "01-design", "probe", run=[(point, 10)], settings={"status": "FAIL_FATAL"})
    _instance(root, "02-kb", "probe", run=[(point, 20)])
    r = _run(ctx, root, codes, "--point", point)
    expect(r, 1, 'source-failed: "01-design"', "SOURCE-RETRY: 1/3", "--attempt 2 --only 01-design",
           problems=problems, label="bukás")
    if "--cycle-dir" in r.stdout + r.stderr:
        problems.append("a ciklus nélküli pont parancsában `--cycle-dir` áll")
    base = root / "specs" / "project-setup" / "plugins" / point
    inp = base / "attempt-01" / "02-kb" / "input.json"
    if not inp.is_file():
        problems.append("a mappa nem `specs/project-setup/plugins/project_setup_sources/attempt-01/<példány>/`")
    else:
        data = json.loads(inp.read_text(encoding="utf-8"))
        if "cycle" in data or (data.get("point") or {}).get("phase") != "project_setup":
            problems.append(f"a bemenet: cycle={data.get('cycle')!r}, point={data.get('point')!r}")
    expect(_run(ctx, root, codes, "--point", point, "--mark-stopped"), 0, problems=problems, label="--mark-stopped")
    _instance(root, "01-design", "probe", run=[(point, 10)])
    r = _run(ctx, root, codes, "--point", point)
    expect(r, 0, problems=problems, label="új kísérlet, PASS")
    if not (base / "attempt-02" / "01-design" / "result.json").is_file():
        problems.append("a megállás utáni hívás nem az `attempt-02/`-ben futott")
    return done(ctx, problems)


def _warnings(ctx):
    """E5b — a válasz `warnings` mezője: `PASS` és `SKIPPED` mellett is `⚠ <példány>: <szöveg>` sor, és a
    `plugin-run-summary.json`-ban; a `warnings` nélküli válasz a mai módon fut; a nem lista `warnings`
    érvénytelen válasz (`FAIL_FATAL`)."""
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
        problems.append("a `warnings` nélküli példánynak is van ⚠ sora")
    summ = _result(root, f"{CYCLE}/plugins/after_spec/plugin-run-summary.json")
    got = {x["instance"]: x.get("warnings") for x in summ["results"]}
    if got.get("01-jira") != ["AD-3: no transition to In Sdd Spec"] or got.get("03-plain") != []:
        problems.append(f"a summary `warnings` mezője: {got}")
    root2, codes2 = _project(ctx, name="bad-warn")
    _instance(root2, "01-bad", "probe", run=[("after_spec", 10)],
              settings={"raw": json.dumps({"contract": 1, "status": "PASS", "message": "x", "warnings": "oops"})})
    r = _run(ctx, root2, codes2, "--point", "after_spec", "--cycle-dir", CYCLE)
    expect(r, 2, "01-bad (probe, command): FAIL_FATAL", "warnings", problems=problems, label="érvénytelen warnings")
    return done(ctx, problems)


def _on_fatal_ask(ctx):
    """E5b — `on_fatal: ask` a `validate_scan`-en: a `FAIL_FATAL` `exit 2` `fatal-ask:` sorral és a három
    választás parancsaival; az újrapróbálás (`--only`) csak a példányt futtatja, a többi eredménye marad;
    a folytatás (`--accept-skip … --reason`) a summary-ban `SKIPPED` `user_decision` mezővel és `⚠` sorral;
    `on_fatal` nélkül a mai megállás; `on_fatal` más ponton figyelmeztetés; érvénytelen érték hiba."""
    problems = []
    # 1. újrapróbálás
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
           problems=problems, label="ask: újrapróbálás")
    again = [ln.split()[0] for ln in _log(root)[before:]]
    if again != ["01-review"]:
        problems.append(f"az újrapróbálás nem csak a példányt futtatta: {again}")
    # 2. folytatás nélküle
    root, codes = _project(ctx, name="ask-skip")
    _instance(root, "01-review", "probe", run=[("validate_scan", 10)], settings={"status": "FAIL_FATAL"}, on_fatal="ask")
    _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND)
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND, "--accept-skip", "01-review")
    expect(r, 2, "--reason", problems=problems, label="--accept-skip ok nélkül")
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND, "--accept-skip", "01-review",
             "--reason", "Confluence down, review later")
    expect(r, 0, "⚠ 01-review", "Confluence down, review later", problems=problems, label="--accept-skip")
    summ = _result(root, f"{ROUND}/plugins/validate_scan/plugin-run-summary.json")
    res = summ["results"][0]
    if res["status"] != "SKIPPED" or (res.get("user_decision") or {}).get("status") != "FAIL_FATAL":
        problems.append(f"a summary: {res}")
    r = _run(ctx, root, codes, "--point", "after_validate", "--round-dir", ROUND, "--accept-skip", "01-review",
             "--reason", "x")
    expect(r, 2, "validate_scan", problems=problems, label="--accept-skip más ponton")
    # 3. on_fatal nélkül: a mai megállás
    root, codes = _project(ctx, name="ask-none")
    _instance(root, "01-review", "probe", run=[("validate_scan", 10)], settings={"status": "FAIL_FATAL"})
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND)
    expect(r, 2, problems=problems, label="on_fatal nélkül")
    if "fatal-ask:" in r.stdout:
        problems.append("`on_fatal` nélkül is `fatal-ask:` sor jött")
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND, "--accept-skip", "01-review",
             "--reason", "x")
    expect(r, 2, "01-review", problems=problems, label="--accept-skip `on_fatal: ask` nélkül")
    # 4. más pont, érvénytelen érték
    _instance(root, "02-other", "probe", run=[("after_spec", 10)], on_fatal="ask")
    _instance(root, "03-bad", "probe", run=[("validate_scan", 30)], on_fatal="maybe")
    r = _run(ctx, root, codes, "list", script="plugin_loader.py")
    expect(r, 0, "on_fatal: ask", "validate_scan", "stop | ask", problems=problems, label="plugin-fa")
    return done(ctx, problems)


def _skip_in_ci_model(ctx):
    """E5b — a CI-ben (`CI=true`) a `skip_in_ci: true` `mcp` példány modellhívás nélkül `SKIPPED` (nincs
    `exit 3`); a CI-n kívül, és `skip_in_ci` nélkül a CI-ben is, hívást kér (`exit 3`)."""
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
    expect(r, 3, problems=problems, label="CI nélkül")
    root, codes = _project(ctx, name="ci-no-flag")
    _code(codes, "mcp", typ="mcp")
    _instance(root, "01-review", "mcp", run=[("validate_scan", 10)], settings={"skip_in_ci": False})
    r = _run(ctx, root, codes, "--point", "validate_scan", "--round-dir", ROUND, env={"CI": "true"})
    expect(r, 3, problems=problems, label="CI, skip_in_ci: false")
    return done(ctx, problems)


def _training_user_skip(ctx):
    """E5b — a `training-round.py` `plugin_items` a `user_decision`-ös `SKIPPED` példányt nem veszi bukottnak."""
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
        problems.append(f"a `user_decision`-ös SKIPPED bukottként áll: {bad} {items}")
    return done(ctx, problems)


ROADMAP_HEAD = "# Roadmap\n\n## Cycle 01 — x\n\n**Viselkedés:** y\n\n"
RM_FIELD = "**Források — a ciklus bemenete:**\n- 01-jira-read: AD-1 Epic — https://jira/AD-1\n\n"


def _src1_roadmap(ctx):
    """E6 — `SRC1` a roadmap-blokkon: futott `cycle_open_sources` mellett a ciklus blokkjának *Források* mezője
    nélkül Must fix (`--temp-only`); a mezővel zöld; futás nélkül álló mező Must fix."""
    problems = []
    root = _src1_project(ctx, [])
    d = root / CYCLE / "plugins" / "cycle_open_sources" / "attempt-01" / "01-jira-read"
    d.mkdir(parents=True)
    (d / "result.json").write_text(json.dumps({"contract": 1, "status": "PASS", "message": "x"}), encoding="utf-8")
    rm = root / "specs" / "roadmap.md"
    rm.write_text(ROADMAP_HEAD + "## Cycle 02 — z\n\n" + RM_FIELD, encoding="utf-8")
    expect(_src1(ctx, root), 1, "SRC1", "01-jira-read", "roadmap.md", problems=problems, label="mező nélkül")
    rm.write_text(ROADMAP_HEAD + RM_FIELD, encoding="utf-8")
    expect(_src1(ctx, root), 0, problems=problems, label="mezővel")
    import shutil
    shutil.rmtree(root / CYCLE / "plugins")
    expect(_src1(ctx, root), 1, "SRC1", "cycle_open_sources", problems=problems, label="mező futás nélkül")
    return done(ctx, problems)


def _src1_implement(ctx):
    """E6 — `SRC1` a `07` kapujában: futott `implement_sources` mellett a `check-log.md` *Források* alszakasza
    nélkül bukás, a példány sorával rendben; futás nélkül nincs mit mérni."""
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
        problems.append(f"futás nélkül is bukás: {rep.bad_msgs}")
    d = cyc / "plugins" / "implement_sources" / "attempt-01" / "01-kb"
    d.mkdir(parents=True)
    (d / "result.json").write_text(json.dumps({"contract": 1, "status": "PASS", "message": "x"}), encoding="utf-8")
    rep = Rep()
    mod.check_implement_sources(cyc, rep, "close")
    if not rep.bad_msgs or "01-kb" not in rep.bad_msgs[0]:
        problems.append(f"a napló nélkül nincs SRC1 bukás: {rep.bad_msgs}")
    log.write_text("# check-log\n\n## Források — kódolási szabályok\n\n- 01-kb: Coding standard — https://wiki/cs\n",
                   encoding="utf-8")
    rep = Rep()
    mod.check_implement_sources(cyc, rep, "close")
    if rep.bad_msgs or not rep.ok_msgs:
        problems.append(f"a példány sorával is bukás: {rep.bad_msgs}")
    return done(ctx, problems)


def _cycle_sources_reader(ctx):
    """E6 — a `cycle-sources.md` olvasója (`doc_parsers.cycle_sources`): a két tábla magyar és angol fejléccel,
    a szerep nyelvfüggetlen kulccsal, a helyőrző sor kimarad; hiányzó fájl → None; a `01` sablonja (hu, en)
    üres táblákat ad."""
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
        problems.append(f"hu Jira-tábla: {got['jira']}")
    if [(r["url"], r["phase"]) for r in got["pages"]] != [("https://x.atlassian.net/wiki/spaces/KB/pages/1", "02")]:
        problems.append(f"hu oldal-tábla: {got['pages']}")
    got = dp.cycle_sources(en)
    if [(r["key"], r["role"]) for r in got["jira"]] != [("AD-7", "given")] or got["pages"]:
        problems.append(f"en: {got}")
    c = ctx.workdir / "specs" / "cycle-03-x"
    c.mkdir(parents=True)
    if dp.cycle_sources(c) is not None:
        problems.append("hiányzó fájlra nem None")
    (c / "cycle-sources.md").write_text(hu, encoding="utf-8")
    if len((dp.cycle_sources(c) or {}).get("jira") or []) != 2:
        problems.append("a mappa útjával nem olvas")
    for lang in ("hu", "en"):
        text = (SCRIPTS.parent / "lang" / lang / "01-add-cycles.md").read_text(encoding="utf-8")
        tpl = text.split("<!-- ANCHOR:cycle-sources-sablon -->", 1)[-1].split("<!-- ANCHOR:", 1)[0]
        if dp.cycle_sources(tpl) != {"jira": [], "pages": []}:
            problems.append(f"{lang}: a sablon nem üres táblákat ad")
    return done(ctx, problems)


def _reference_pointers(ctx):
    """E7 — a `conventions.md` két új referencia-sora: a `knowledge_base_pointer` és a
    `confluence_publish_target` a mutatót adja (hu és en címke), `nincs` / `none` / `undecided` / `—` /
    helyőrző mellett None; a sablon (hu, en) és a `00` interjúja (hu, en) a két sort tartalmazza."""
    sys.path.insert(0, str(SCRIPTS))
    import doc_parsers as dp
    problems = []
    kb = "https://alespec-edu.atlassian.net/wiki/spaces/companykno/overview?homepageId=1769649"
    target = "https://alespec-edu.atlassian.net/wiki/spaces/dtdemo/folder/4325642"
    hu = (f"# K\n\n## Projekt referenciák\n\n- **LLD (Low Level Design):** docs/lld.md\n"
          f"- **Céges tudásbázis:** {kb} — kódolási standardok\n"
          f"- **Generált dokumentumok a Confluence-ben:** <{target}> — a doc-sync célja\n")
    # a szakaszcímet a telepített nyelven keresi (a forrásfa magyar, mint az `lld_pointer`-nél): az angol
    # címkéket ezért a magyar cím alatt méri
    en = (f"# C\n\n## Projekt referenciák\n\n- **Company knowledge base:** `{kb}` — standards\n"
          f"- **Generated docs in Confluence:** {target}\n")
    for label, text in (("hu", hu), ("en", en)):
        if dp.knowledge_base_pointer(text) != kb or dp.confluence_publish_target(text) != target:
            problems.append(f"{label}: {dp.knowledge_base_pointer(text)!r}, {dp.confluence_publish_target(text)!r}")
    for value in ("nincs — még nincs tudásbázis", "none — not yet", "undecided", "—", "_(egy URL)_", ""):
        text = f"# K\n\n## Projekt referenciák\n\n- **Céges tudásbázis:** {value}\n- **Generált dokumentumok a Confluence-ben:** {value}\n"
        if dp.knowledge_base_pointer(text) is not None or dp.confluence_publish_target(text) is not None:
            problems.append(f"`{value}` mellett nem None")
    if dp.knowledge_base_pointer("# K\n\n## Projekt referenciák\n\n- **LLD:** x\n") is not None:
        problems.append("hiányzó sorra nem None")
    root = SCRIPTS.parent
    for rel, needles in (("lang/hu/00-project-setup.md", ("**Céges tudásbázis:**", "**Generált dokumentumok a Confluence-ben:**")),
                         ("lang/en/00-project-setup.md", ("**Company knowledge base:**", "**Generated docs in Confluence:**")),
                         # a referencia-kérdéseket a beállítás motorja teszi fel (a `00` skill vékony közvetítő)
                         ("scripts/setup-engine.py", ("Céges tudásbázis", "Generált dokumentumok a Confluence-ben",
                                                      "Company knowledge base", "Generated docs in Confluence"))):
        text = (root / rel).read_text(encoding="utf-8")
        for n in needles:
            if n not in text:
                problems.append(f"{rel}: nincs benne {n}")
    return done(ctx, problems)


def _secret_identifier(ctx):
    """A titok- és paraméternevek azonosítóját az `/as-project-setup` minden pluginnál megkérdezi
    (`<AZONOSÍTÓ>_<NÉV>`, sorszám nélkül): a `00` skillje (hu, en) kimondja, a pluginok
    `setup.json`-ja nem javasol sorszámos nevet, és minden `*_env` beállításuk `secret-name` kérdés (a közös
    azonosító-kérdés ezekre fut)."""
    problems = []
    root = SCRIPTS.parent
    # az azonosító-kérdést a `./alespec plugin setup` teszi fel, minden pluginnál (a `00` skill már nem)
    keys = json.loads((root / "lang" / "status-keys.json").read_text(encoding="utf-8"))
    for lang in ("hu", "en"):
        if not all(keys[lang]["ui"].get(k) for k in ("plc_ident_label", "plc_ident_help")):
            problems.append(f"status-keys {lang}: nincs benne az azonosító-kérdés")
    if "identifier" not in (root / "scripts" / "alespec_plugin_cli.py").read_text(encoding="utf-8"):
        problems.append("alespec_plugin_cli.py: nem kérdezi az azonosítót")
    schemas = sorted((root / "plugins").glob("*/setup.json"))
    if len(schemas) != len(list((root / "plugins").glob("*/plugin.json"))):
        problems.append("nem minden gyári pluginnak van `setup.json`-ja")
    for sp in schemas:
        schema = json.loads(sp.read_text(encoding="utf-8"))
        settings = json.loads((sp.parent / "plugin.json").read_text(encoding="utf-8"))["defaults"]["plugin_settings"]
        secret_qs = {q["id"]: q for q in schema["questions"] if q["type"] == "secret-name"}
        for q in secret_qs.values():
            if re.search(r"\d", q.get("suffix", "")):
                problems.append(f"{sp.parent.name}: sorszámos titoknév-végződés: {q['suffix']}")
        for key in settings:
            if key.endswith("_env") and key not in secret_qs:
                problems.append(f"{sp.parent.name}: a `{key}` nem `secret-name` kérdés")
        for lang in ("hu", "en"):
            text = (sp.parent / "lang" / lang / "setup.json").read_text(encoding="utf-8")
            if re.search(r"<NN>_|_<NN>|\b[A-Z][A-Z_]*_\d\d_[A-Z]", text):
                problems.append(f"{sp.parent.name} ({lang}): sorszámos titoknév-javaslat")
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
    ("plugin-run/secret-identifier", _secret_identifier),
    ("plugin-run/warnings", _warnings),
    ("plugin-run/on-fatal-ask", _on_fatal_ask),
    ("plugin-run/skip-in-ci-model", _skip_in_ci_model),
    ("training-round/user-decision-skip", _training_user_skip),
    ("analyze-gate-check/src1-roadmap", _src1_roadmap),
    ("validate-gate-check/src1-implement-sources", _src1_implement),    ("doc-parsers/cycle-sources", _cycle_sources_reader),    ("doc-parsers/reference-pointers", _reference_pointers),
]
