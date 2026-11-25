#!/usr/bin/env python3
"""A Sonar-plugin `verdict` hookja — a SonarQube Quality Gate az API-ból, nem a riportból.

A `static-checks.py` a `sonar` sor parancsa (a scanner) után hívja, az `AS_EXIT` (a scanner
kilépő kódja) és az `AS_LOG` mellett; az ítéletet a `result.json`-ba írja (`AS_OUT_DIR`), a
riportot a `sonar-report.md`-be ugyanoda. Két hívás:
  GET /api/qualitygates/project_status   → QG státusz + a BUKOTT feltételek
  GET /api/issues/search                 → nyitott találatok súlyosság szerint

A megfeleltetés (a `result.json` ítélete):
  · a scanner nem nulla kódja → `4` (az elemzés el sem indult — környezeti hiba);
  · QG `OK` → `PASS` (a MINOR / INFO találat nem blokkol);
  · QG bukás BLOCKER / CRITICAL / MAJOR találattal → `FAIL`, a blokkoló találatok tételenként
    (`Sonar: <szabály> <fájl>:<sor> (<SEVERITY>)` — a leállási számláló erre egyezik), a bukott
    feltételek nem blokkoló küszöb-tételként mellettük;
  · QG bukás blokkoló találat NÉLKÜL (a QG1 ág) → `FAIL` küszöb-tételekkel
    (`Sonar QG: <feltétel>`, `threshold: true`) — a javítás útja a plugin javítási útmutatója:
    konkrét munkatétel a bukott feltételre, vagy, ha a küszöb nem a ciklus hatókörében javítható,
    STOP és ember; üres munkalistával javító nem indul;
  · a futás effektív `none` módja → `10` (nem fut);
  · konfigurációs hiba (hiányzó mező, cím, kulcs, token, ciklus, PR-azonosító) → `2`;
  · az API hibája vagy elérhetetlensége → `4` (környezeti hiba).

Melyik mező dönt: a futás effektív Sonar-módja (`sonar_common.effective_mode`) — a központi
CI-ben a `Sonar mode in CI`, minden más futásban a `Sonar mode in cycle`. A cím és a kulcs a
futás céljából (`sonar_common.run_target`): a ciklus-mező ágán a betöltési sorrend szerint (env
var → `.alespec-secrets/` → `.alespec-env/sonar.env`), végül a `sonar-project.properties`; a
kulcs ciklusonként külön (`<kulcs>-cycle-NN`). A CI-mező `remote` ágán minden a CI
környezetéből jön, a kulcs ÁLLANDÓ, és a kapu a PR Quality Gate-jét kérdezi
(`pullRequest=<AS_PR_ID>`); `remote` módban a token kötelező.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import base64
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sonar_common as sc  # noqa: E402  — a keret moduljait is ő teszi elérhetővé
from lang_keys import fld, sec, ui  # noqa: E402

BLOCKING = ("BLOCKER", "CRITICAL", "MAJOR")
ALL_SEVERITIES = ("BLOCKER", "CRITICAL", "MAJOR", "MINOR", "INFO")


def api_get(base_url, path, params, token):
    url = f"{base_url.rstrip('/')}{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url)
    if token:
        # A Sonar tokent user-névként, üres jelszóval is elfogadja (basic auth).
        raw = base64.b64encode(f"{token}:".encode()).decode()
        req.add_header("Authorization", f"Basic {raw}")
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def wait_for_analysis(base_url, key, token, timeout):
    """Megvárja, míg a szerver feldolgozza a scanner feltöltését (compute engine).

    A scanner a feltöltés után visszatér, a Quality Gate viszont csak a háttérfeldolgozás
    végén áll elő; előtte a lekérdezés `NONE`-t ad, ami hamis küszöb-bukásnak látszana.
    Hiba vagy időtúllépés esetén csendben továbblép (a gate maga dönt)."""
    import time
    deadline = time.time() + timeout
    while True:
        try:
            data = api_get(base_url, "/api/ce/component", {"component": key}, token)
        except Exception:
            return
        if not data.get("queue"):
            return
        if time.time() >= deadline:
            print(ui("sg_still_processing"),
                  file=sys.stderr)
            return
        time.sleep(3)


def from_properties(repo):
    p = Path(repo) / "sonar-project.properties"
    if not p.exists():
        return None, None
    text = p.read_text(encoding="utf-8", errors="replace")
    key = re.search(r"^sonar\.projectKey\s*=\s*(\S+)", text, re.MULTILINE)
    host = re.search(r"^sonar\.host\.url\s*=\s*(\S+)", text, re.MULTILINE)
    return (host.group(1) if host else None), (key.group(1) if key else None)


def cycle_key(key, cycle):
    """A `sonar-project.properties` kulcsa a ciklus utótagjával (ciklusonkénti kulcs)."""
    return sc.project_key_for(key, cycle)


def fmt_condition(cond):
    metric = cond.get("metricKey", "?")
    actual = cond.get("actualValue", "?")
    op = {"GT": ">", "LT": "<"}.get(cond.get("comparator", ""), cond.get("comparator", ""))
    threshold = cond.get("errorThreshold", "?")
    return ui("sg_c158", metric=metric, actual=actual, op=op, threshold=threshold)


def write_report(out_path, status, failed, counts, issues, project_key):
    lines = [f"# Sonar Quality Gate — {project_key}", "",
             f"**Quality Gate:** {status}", ""]
    if failed:
        lines += [f"## {sec('failed_conditions')}", ""]
        lines += [f"- {fmt_condition(c)}" for c in failed] + [""]
    lines += [f"## {sec('open_findings_by_sev')}", "",
              f"| {fld('f_severity')} | {fld('f_count')} |", "|---|---|"]
    lines += [f"| {sev} | {counts.get(sev, 0)} |" for sev in ALL_SEVERITIES]
    lines += [""]
    blocking = [i for i in issues if i.get("severity") in BLOCKING]
    if blocking:
        lines += [f"## {sec('blocking_findings')}", ""]
        for i in blocking:
            comp = i.get("component", "").split(":")[-1]
            line = i.get("line", "?")
            lines.append(f"- **{i.get('severity')}** — `{comp}:{line}` — "
                         f"{i.get('message', '')} _({i.get('rule', '')})_")
        lines += [""]
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))


def _result(out_dir, data):
    (Path(out_dir) / "result.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                                               encoding="utf-8")


def main():
    ctx = sc.hook_context()
    conv, in_ci, cycle, out_dir = ctx["conv"], ctx["ci"], ctx["cycle"], ctx["out"]
    plugin = os.environ.get("AS_PLUGIN_NAME") or "sonar"
    code = os.environ.get("AS_EXIT", "0").strip() or "0"
    if code != "0":
        print(ui("stc_c195", code=code), file=sys.stderr)
        return 4
    mode, field, mode_err = sc.effective_mode(conv, ci=in_ci)
    if not mode and not mode_err:
        _, mode_err = sc.read_mode(conv, strict=True)
    if mode_err:
        print(ui("sg_error_prefix") + mode_err, file=sys.stderr)
        return 2
    for warning in sc.local_mode_warnings(conv):
        print(warning, file=sys.stderr)
    if mode == "none":
        print(ui("sg_skipped", v1=field))
        return 10
    ci_remote = mode == "remote" and in_ci
    if not cycle and not ci_remote:
        print(ui("sg_no_cycle", v1=field, mode=mode), file=sys.stderr)
        return 2
    target = sc.run_target(conv, mode, in_ci, cycle)
    if ci_remote:
        missing = [n for n in target["missing"] if not n.startswith("AS_")]
        if missing:
            print(ui("sg_error_prefix") + sc.ci_missing_message(missing), file=sys.stderr)
            return 2
        if not (target["pr"] or {}).get("AS_PR_ID"):
            print(ui("sg_no_pr", v1=field), file=sys.stderr)
            return 2
    url, key = target["url"], target["key"]
    if not (url and key) and not ci_remote:
        p_url, p_key = from_properties(".")
        url = url or p_url
        key = key or (p_key and cycle_key(p_key, cycle))
    token = target["token"]
    if mode == "remote" and not token:
        print(ui("sg_no_token", v1=field), file=sys.stderr)
        return 2
    if not url or not key:
        print(ui("sg_no_address"), file=sys.stderr)
        return 2

    wait_for_analysis(url, key, token, int(os.environ.get("AS_SONAR_WAIT") or 120))
    params = {"projectKey": key}
    pr_id = (target["pr"] or {}).get("AS_PR_ID") if ci_remote else None
    if pr_id:
        params["pullRequest"] = pr_id
    try:
        qg = api_get(url, "/api/qualitygates/project_status", params, token)
    except urllib.error.HTTPError as e:
        print(ui("sg_api_code", code=e.code, reason=e.reason), file=sys.stderr)
        return 4
    except Exception as e:
        print(ui("sg_api_unreachable", e=e), file=sys.stderr)
        return 4

    status = qg.get("projectStatus", {}).get("status", "NONE")
    conditions = qg.get("projectStatus", {}).get("conditions", [])
    failed = [c for c in conditions if c.get("status") == "ERROR"]

    iparams = {"componentKeys": key, "resolved": "false", "ps": "50",
               "severities": ",".join(ALL_SEVERITIES)}
    if pr_id:
        iparams["pullRequest"] = pr_id
    if target.get("organization"):
        iparams["organization"] = target["organization"]
    try:
        data = api_get(url, "/api/issues/search", iparams, token)
        issues = data.get("issues", [])
        facets_total = data.get("total", len(issues))
    except Exception as e:
        print(ui("sg_findings_failed", e=e), file=sys.stderr)
        issues, facets_total = [], 0

    counts = {sev: sum(1 for i in issues if i.get("severity") == sev) for sev in ALL_SEVERITIES}
    blocking = [i for i in issues if i.get("severity") in BLOCKING]

    print(f"Sonar Quality Gate — {key}" + (f" (pull request: {pr_id})" if pr_id else ""))
    print(ui("sg_qg_status", status=status))
    print("  " + ui("sg_findings_label") + ", ".join(f"{s}={counts[s]}" for s in ALL_SEVERITIES)
          + (ui("sg_total_open", facets_total=facets_total) if facets_total else ""))
    if failed:
        print(ui("sg_failed_conditions"))
        for c in failed:
            print(f"    · {fmt_condition(c)}")
    if blocking:
        print(ui("sg_blocking_findings"))
        for i in blocking[:20]:
            comp = i.get("component", "").split(":")[-1]
            print(f"    · {i.get('severity')} — {comp}:{i.get('line', '?')} — {i.get('message', '')}")

    report = (Path(out_dir) / "sonar-report.md") if out_dir else None
    if report:
        write_report(report, status, failed, counts, issues, key)
        print(f"  Riport: {report.as_posix()}")
    artifacts = [report.as_posix()] if report else []

    def finding_item(i):
        comp = i.get("component", "").split(":")[-1]
        where = f"{comp}:{i.get('line', '?')}"
        item = {"id": f"Sonar: {i.get('rule', '?')} {where} ({i.get('severity')})",
                "title": i.get("message", "") or i.get("rule", "?"), "severity": i.get("severity"),
                "location": where, "blocking": True}
        if report:
            item["evidence"] = report.as_posix()
        return item

    def condition_item(c, blocking_):
        item = {"id": f"Sonar QG: {fmt_condition(c)}", "title": fmt_condition(c), "threshold": True,
                "blocking": blocking_}
        if report:
            item["evidence"] = report.as_posix()
        return item

    result = {"plugin": plugin, "row": ctx["row"], "verdict": "PASS", "items": [], "artifacts": artifacts}
    if status == "OK":
        print("VERDICT: PASS")
    elif blocking:
        print(ui("sg_verdict_finding"))
        result.update(verdict="FAIL", reason=ui("sg_reason_finding", n=len(blocking)),
                      items=[finding_item(i) for i in blocking] + [condition_item(c, False) for c in failed])
    else:
        print(ui("sg_verdict_threshold"))
        items = [condition_item(c, True) for c in failed] or [
            {"id": f"Sonar QG: {status}", "title": ui("sg_qg_status", status=status).strip(),
             "threshold": True, "blocking": True}]
        result.update(verdict="FAIL", reason=ui("sg_reason_threshold", n=len(items)), items=items)
    if out_dir:
        _result(out_dir, result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
