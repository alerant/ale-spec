"""T0/scripts — a `trivy-fs` gyári plugin, token nélkül; a hamis konténer-futtató a
`t0plugins_gitleaks.py`-é."""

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
    """E9 — a `trivy-fs`: a `validate` és a `selftest` zöld; a `HIGH`, javított verzióval bíró
    sebezhetőség egy `FAIL_FIXABLE` tétel (`trivy:<CVE>:<csomag>:<lock-fájl>`, a telepített verzió
    változásakor is ugyanaz), a javítás nélküli `CRITICAL` és a `MEDIUM` csak a riportban; az
    `ignore_unfixed: false` a javítás nélkülit is tétellé teszi; a scan `fs --scanners vuln`;
    tiszta → `PASS`; futtató nélkül és olvashatatlan riportnál `FAIL_FATAL`."""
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
               problems=problems, label=f"{n}. kör")
        try:
            res = _result(root, f"{rd}/plugins/validate_scan/04-trivy-fs/result.json")
            ids.append([it["id"] for it in res.get("items", [])])
            report = (root / rd / "plugins/validate_scan/04-trivy-fs/trivy-report.md").read_text(encoding="utf-8")
            if "CVE-2024-0002" not in report or "CVE-2024-0003" not in report:
                problems.append(f"{n}. kör: a nem-tétel sebezhetőségek nincsenek a riportban")
        except (OSError, ValueError) as e:
            problems.append(f"{n}. kör: a válasz nem olvasható: {e}")
    if ids != [["trivy:CVE-2024-0001:lodash:package-lock.json"]] * 2:
        problems.append(f"a tételek: {ids}")
    log = (ctx.workdir / "runtime.log").read_text(encoding="utf-8") if (ctx.workdir / "runtime.log").is_file() else ""
    if " fs --scanners vuln " not in log:
        problems.append(f"a scan nem `fs --scanners vuln`: {log[-200:]}")
    _instance(root, "04-trivy-fs", "trivy-fs", run=[("validate_scan", 40)], settings={"ignore_unfixed": False})
    r, rd = run_point(ctx, root, "validate_scan", 3, env)
    expect(r, 1, "CVE-2024-0002", "no fixed version yet", problems=problems, label="ignore_unfixed: false")
    out.write_text(json.dumps({"SchemaVersion": 2, "Results": [{"Target": "package-lock.json"}]}), encoding="utf-8")
    r, _ = run_point(ctx, root, "validate_scan", 4, env)
    expect(r, 0, "04-trivy-fs (trivy-fs, command): PASS", problems=problems, label="tiszta")
    out.write_text("{not json", encoding="utf-8")
    r, _ = run_point(ctx, root, "validate_scan", 5, env)
    expect(r, 2, "FAIL_FATAL", "no readable report", problems=problems, label="olvashatatlan riport")
    r, _ = run_point(ctx, root, "validate_scan", 6, no_runtime_env(ctx))
    expect(r, 2, "04-trivy-fs (trivy-fs, command): FAIL_FATAL", "Install podman or docker", problems=problems,
           label="nincs futtató")
    r = _run(ctx, root, PLUGINS, "--check", "04-trivy-fs", env=no_runtime_env(ctx))
    expect(r, 2, "FAIL_FATAL", problems=problems, label="check nincs futtató")
    return done(ctx, problems)


CASES = [("trivy-fs/scan", _trivy)]
