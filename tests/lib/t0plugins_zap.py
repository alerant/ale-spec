"""T0/scripts — a `zap` gyári plugin, token nélkül; a hamis konténer-futtató a
`t0plugins_gitleaks.py`-é (a `-v <ideiglenes>:/zap/wrk` csatolás és a `-J zap.json` alapján)."""

import json

from .t0scripts import done, expect
from .t0plugins import _instance, _project, _result, _run
from .t0plugins_gitleaks import PLUGINS, fake_env, fakebin, no_runtime_env, shape

CYCLE = "specs/cycle-01-x"


def _zap_json():
    return {"@version": "2.15.0", "site": [{"@name": "http://127.0.0.1:8080", "alerts": [
        {"pluginid": "10038", "alert": "Content Security Policy (CSP) Header Not Set", "riskcode": "2",
         "riskdesc": "Medium (High)", "instances": [{"uri": "http://127.0.0.1:8080/", "method": "GET"},
                                                     {"uri": "http://127.0.0.1:8080/login", "method": "GET"}]},
        {"pluginid": "10010", "alert": "Cookie No HttpOnly Flag", "riskcode": "1", "riskdesc": "Low (Medium)",
         "instances": [{"uri": "http://127.0.0.1:8080/login", "method": "GET"}]},
        {"pluginid": "40012", "alert": "Cross Site Scripting (Reflected)", "riskcode": "3", "riskdesc": "High",
         "instances": [{"uri": "http://127.0.0.1:8080/search?q=x", "method": "GET"}]}]}]}


def _deploy(ctx, root, env, attempt):
    return _run(ctx, root, PLUGINS, "--point", "after_deploy", "--cycle-dir", CYCLE, "--attempt", str(attempt),
                env=env)


def _zap(ctx):
    """E9 — a `zap`: a `validate` és a `selftest` zöld (a cél nélküli `selftest` csak figyelmeztet);
    üres `target_url`-lel a `check` és a futás `FAIL_FATAL`; az `after_deploy` ponton a `high`
    riasztás és a ZAP `FAIL` szintű szabálya (a kimenet `FAIL-NEW` sora) tétel (`zap:<szabály>`), a
    többi a riportban, és a pont megáll (`exit 2`); `fail_risk: none` mellett csak a `FAIL` szabály;
    tiszta → `PASS`; futtató nélkül `FAIL_FATAL`; a scan a célra, `-J zap.json`-nal indul."""
    problems = []
    shape(ctx, "zap", problems)
    root, _ = _project(ctx)
    fake = fakebin(ctx)
    out = ctx.workdir / "zap.json"
    env = fake_env(ctx, fake, default=out)
    _instance(root, "06-zap", "zap", run=[("after_deploy", 10)])
    r = _run(ctx, root, PLUGINS, "--check", "06-zap", env=env)
    expect(r, 2, "FAIL_FATAL", "target_url", problems=problems, label="check cél nélkül")
    r = _deploy(ctx, root, env, 1)
    expect(r, 2, "06-zap (zap, command): FAIL_FATAL", "target_url", problems=problems, label="futás cél nélkül")
    target = "http://127.0.0.1:8080"
    _instance(root, "06-zap", "zap", run=[("after_deploy", 10)], settings={"target_url": target})
    r = _run(ctx, root, PLUGINS, "--check", "06-zap", env=env)
    expect(r, 0, "06-zap: PASS", target, problems=problems, label="check céllal")
    out.write_text(json.dumps(_zap_json()), encoding="utf-8")
    env["FAKE_STDOUT"] = "FAIL-NEW: Cookie No HttpOnly Flag [10010] x 1\nWARN-NEW: CSP Header Not Set [10038] x 2"
    r = _deploy(ctx, root, env, 2)
    expect(r, 2, "06-zap (zap, command): FAIL_FIXABLE", "zap:40012", "zap:10010", "MEGÁLLÁS",
           problems=problems, label="FAIL szintű riasztások")
    try:
        res = _result(root, f"{CYCLE}/test-report/merge-deploy-test/plugins/after_deploy/attempt-02/06-zap/result.json")
        ids = sorted(it["id"] for it in res.get("items", []))
        if ids != ["zap:10010", "zap:40012"]:
            problems.append(f"a tételek: {ids}")
    except (OSError, ValueError) as e:
        problems.append(f"a válasz nem olvasható: {e}")
    log = (ctx.workdir / "runtime.log").read_text(encoding="utf-8") if (ctx.workdir / "runtime.log").is_file() else ""
    if f"zap-baseline.py -t {target}" not in log or "-J zap.json" not in log:
        problems.append(f"a scan parancsa: {log[-300:]}")
    _instance(root, "06-zap", "zap", run=[("after_deploy", 10)], settings={"target_url": target, "fail_risk": "none"})
    r = _deploy(ctx, root, env, 3)
    expect(r, 2, "zap:10010", problems=problems, label="fail_risk: none")
    if "zap:40012" in r.stdout:
        problems.append("fail_risk: none mellett a high riasztás is tétel")
    env["FAKE_STDOUT"] = "PASS"
    out.write_text(json.dumps({"site": [{"alerts": []}]}), encoding="utf-8")
    _instance(root, "06-zap", "zap", run=[("after_deploy", 10)], settings={"target_url": target})
    r = _deploy(ctx, root, env, 4)
    expect(r, 0, "06-zap (zap, command): PASS", problems=problems, label="tiszta")
    r = _deploy(ctx, root, no_runtime_env(ctx), 5)
    expect(r, 2, "FAIL_FATAL", "Install podman or docker", problems=problems, label="nincs futtató")
    return done(ctx, problems)


CASES = [("zap/scan", _zap)]
