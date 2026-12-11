"""T0/scripts — the `zap` factory plugin, without a token; the fake container runtime is
`t0plugins_gitleaks.py`'s (based on the `-v <temporary>:/zap/wrk` mount and `-J zap.json`)."""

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
    """E9 — `zap`: `validate` and `selftest` are green (`selftest` without a target only warns);
    with an empty `target_url` both `check` and the run are `FAIL_FATAL`; at the `after_deploy` point the `high`
    alert and ZAP's `FAIL`-level rule (the output's `FAIL-NEW` line) are items (`zap:<rule>`), the
    rest is in the report, and the point stops (`exit 2`); with `fail_risk: none` only the `FAIL` rule;
    clean → `PASS`; without a runtime `FAIL_FATAL`; the scan starts on the target, with `-J zap.json`."""
    problems = []
    shape(ctx, "zap", problems)
    root, _ = _project(ctx)
    fake = fakebin(ctx)
    out = ctx.workdir / "zap.json"
    env = fake_env(ctx, fake, default=out)
    _instance(root, "06-zap", "zap", run=[("after_deploy", 10)])
    r = _run(ctx, root, PLUGINS, "--check", "06-zap", env=env)
    expect(r, 2, "FAIL_FATAL", "target_url", problems=problems, label="check without target")
    r = _deploy(ctx, root, env, 1)
    expect(r, 2, "06-zap (zap, command): FAIL_FATAL", "target_url", problems=problems, label="run without target")
    target = "http://127.0.0.1:8080"
    _instance(root, "06-zap", "zap", run=[("after_deploy", 10)], settings={"target_url": target})
    r = _run(ctx, root, PLUGINS, "--check", "06-zap", env=env)
    expect(r, 0, "06-zap: PASS", target, problems=problems, label="check with target")
    out.write_text(json.dumps(_zap_json()), encoding="utf-8")
    env["FAKE_STDOUT"] = "FAIL-NEW: Cookie No HttpOnly Flag [10010] x 1\nWARN-NEW: CSP Header Not Set [10038] x 2"
    r = _deploy(ctx, root, env, 2)
    expect(r, 2, "06-zap (zap, command): FAIL_FIXABLE", "zap:40012", "zap:10010", "MEGÁLLÁS",
           problems=problems, label="FAIL-level alerts")
    try:
        res = _result(root, f"{CYCLE}/test-report/merge-deploy-test/plugins/after_deploy/attempt-02/06-zap/result.json")
        ids = sorted(it["id"] for it in res.get("items", []))
        if ids != ["zap:10010", "zap:40012"]:
            problems.append(f"the items: {ids}")
    except (OSError, ValueError) as e:
        problems.append(f"the response is not readable: {e}")
    log = (ctx.workdir / "runtime.log").read_text(encoding="utf-8") if (ctx.workdir / "runtime.log").is_file() else ""
    if f"zap-baseline.py -t {target}" not in log or "-J zap.json" not in log:
        problems.append(f"the scan command: {log[-300:]}")
    _instance(root, "06-zap", "zap", run=[("after_deploy", 10)], settings={"target_url": target, "fail_risk": "none"})
    r = _deploy(ctx, root, env, 3)
    expect(r, 2, "zap:10010", problems=problems, label="fail_risk: none")
    if "zap:40012" in r.stdout:
        problems.append("with fail_risk: none the high alert is an item too")
    env["FAKE_STDOUT"] = "PASS"
    out.write_text(json.dumps({"site": [{"alerts": []}]}), encoding="utf-8")
    _instance(root, "06-zap", "zap", run=[("after_deploy", 10)], settings={"target_url": target})
    r = _deploy(ctx, root, env, 4)
    expect(r, 0, "06-zap (zap, command): PASS", problems=problems, label="clean")
    r = _deploy(ctx, root, no_runtime_env(ctx), 5)
    expect(r, 2, "FAIL_FATAL", "Install podman or docker", problems=problems, label="no runtime")
    return done(ctx, problems)


CASES = [("zap/scan", _zap)]
