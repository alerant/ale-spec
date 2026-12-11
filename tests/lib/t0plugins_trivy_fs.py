"""T0/scripts — the `trivy-fs` factory plugin, without a token; the fake container runtime is
`t0plugins_gitleaks.py`'s."""

import json

from .t0scripts import done, expect
from .t0plugins import _instance, _project, _result, _run
from .t0plugins_gitleaks import PLUGINS, fake_env, fakebin, no_runtime_env, run_point, shape


def _report(fixed="1.2.6", installed="1.2.3"):
    return {"SchemaVersion": 2, "Results": [
        {"Target": "package-lock.json", "Class": "lang-pkgs", "Type": "npm", "Vulnerabilities": [
            {"VulnerabilityID": "CVE-2024-0001", "PkgName": "lodash", "InstalledVersion": installed,
             "FixedVersion": fixed, "Severity": "HIGH", "Title": "Prototype pollution"},
            {"VulnerabilityID": "CVE-2024-0002", "PkgName": "minimist", "InstalledVersion": "0.0.8",
             "FixedVersion": "", "Severity": "CRITICAL", "Title": "No fix yet"},
            {"VulnerabilityID": "CVE-2024-0003", "PkgName": "debug", "InstalledVersion": "2.6.8",
             "FixedVersion": "2.6.9", "Severity": "MEDIUM", "Title": "ReDoS"}]},
        {"Target": "poetry.lock", "Class": "lang-pkgs", "Type": "poetry"}]}


def _trivy(ctx):
    """E9 — `trivy-fs`: `validate` and `selftest` are green; a `HIGH` vulnerability with a fixed
    version is one `FAIL_FIXABLE` item (`trivy:<CVE>:<package>:<lock file>`, the same when the installed
    version changes), the unfixed `CRITICAL` and the `MEDIUM` only in the report;
    `ignore_unfixed: false` makes the unfixed one an item too; the scan is `fs --scanners vuln`;
    clean → `PASS`; without a runtime and with an unreadable report `FAIL_FATAL`."""
    problems = []
    shape(ctx, "trivy-fs", problems)
    root, _ = _project(ctx)
    fake = fakebin(ctx)
    out = ctx.workdir / "trivy.json"
    env = fake_env(ctx, fake, fs=out)
    _instance(root, "04-trivy-fs", "trivy-fs", run=[("validate_scan", 40)])
    ids = []
    for n, installed in ((1, "1.2.3"), (2, "1.2.4")):
        out.write_text(json.dumps(_report(installed=installed)), encoding="utf-8")
        r, rd = run_point(ctx, root, "validate_scan", n, env)
        expect(r, 1, "04-trivy-fs (trivy-fs, command): FAIL_FIXABLE", "CVE-2024-0001", "fixed in 1.2.6",
               problems=problems, label=f"round {n}")
        try:
            res = _result(root, f"{rd}/plugins/validate_scan/04-trivy-fs/result.json")
            ids.append([it["id"] for it in res.get("items", [])])
            report = (root / rd / "plugins/validate_scan/04-trivy-fs/trivy-report.md").read_text(encoding="utf-8")
            if "CVE-2024-0002" not in report or "CVE-2024-0003" not in report:
                problems.append(f"round {n}: the non-item vulnerabilities are not in the report")
        except (OSError, ValueError) as e:
            problems.append(f"round {n}: the response is not readable: {e}")
    if ids != [["trivy:CVE-2024-0001:lodash:package-lock.json"]] * 2:
        problems.append(f"the items: {ids}")
    log = (ctx.workdir / "runtime.log").read_text(encoding="utf-8") if (ctx.workdir / "runtime.log").is_file() else ""
    if " fs --scanners vuln " not in log:
        problems.append(f"the scan is not `fs --scanners vuln`: {log[-200:]}")
    _instance(root, "04-trivy-fs", "trivy-fs", run=[("validate_scan", 40)], settings={"ignore_unfixed": False})
    r, rd = run_point(ctx, root, "validate_scan", 3, env)
    expect(r, 1, "CVE-2024-0002", "no fixed version yet", problems=problems, label="ignore_unfixed: false")
    out.write_text(json.dumps({"SchemaVersion": 2, "Results": [{"Target": "package-lock.json"}]}), encoding="utf-8")
    r, _ = run_point(ctx, root, "validate_scan", 4, env)
    expect(r, 0, "04-trivy-fs (trivy-fs, command): PASS", problems=problems, label="clean")
    out.write_text("{not json", encoding="utf-8")
    r, _ = run_point(ctx, root, "validate_scan", 5, env)
    expect(r, 2, "FAIL_FATAL", "no readable report", problems=problems, label="unreadable report")
    r, _ = run_point(ctx, root, "validate_scan", 6, no_runtime_env(ctx))
    expect(r, 2, "04-trivy-fs (trivy-fs, command): FAIL_FATAL", "Install podman or docker", problems=problems,
           label="no runtime")
    r = _run(ctx, root, PLUGINS, "--check", "04-trivy-fs", env=no_runtime_env(ctx))
    expect(r, 2, "FAIL_FATAL", problems=problems, label="check, no runtime")
    return done(ctx, problems)


CASES = [("trivy-fs/scan", _trivy)]
