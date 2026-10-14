#!/usr/bin/env python3
"""SonarQube Quality Gate kapu — az API-ból, nem a riportból (07-validate).

Miért kell: ma az orchestrátornak (vagy a test-runnernek) be kell olvasnia a
`sonar-report.md`/`.html`-t, és LLM-ben kell eldöntenie, hogy (a) átment-e a
Quality Gate, (b) van-e BLOCKER/CRITICAL/MAJOR finding, és (c) a kapu findingra
vagy küszöbre bukott-e (QG1 ág). Mindhárom kérdésre a Sonar Web API pontos,
gépi választ ad — a riport maradhat bizonyítéknak, de olvasni nem kell.

Két hívás:
  GET /api/qualitygates/project_status   → QG státusz + a BUKOTT feltételek
                                           (metrika, küszöb, tényleges érték)
  GET /api/issues/search                 → nyitott findingek súlyosság szerint

Kilépő kód — ez dönt, nem az LLM ítélete:
  0 = Quality Gate OK (a MINOR/INFO találatok nem blokkolnak)
  1 = QG FAIL **finding miatt** → van BLOCKER/CRITICAL/MAJOR; a kiírt lista
      lesz a `## Validációs javítások` javító-taskok forrása
  3 = QG FAIL **küszöb miatt, blokkoló finding NÉLKÜL** → ez a QG1 ág:
      TILOS üres hibalistával fixert indítani. A bukott feltétel (pl.
      `new_coverage 71.2% < 80%`) alapján vagy konkrét lefedettségi task
      készül, vagy STOP + humán (projekt-szintű küszöb).
  2 = használati hiba (hiányzó paraméter, elérhetetlen API, ismeretlen projekt)

Melyik mező dönt: a futás effektív Sonar-módja (`sonar_common.effective_mode`) — a
központi CI-ben a `Sonar mode in CI`, minden más futásban a `Sonar mode in cycle`; az
effektív `none` → `VERDICT: SKIPPED`.

Paraméterek: `--url`, `--project-key`, `--token`. Ha nincs megadva, a futás célja
(`sonar_common.run_target`) adja: a ciklus-mező ágán a betöltési sorrend szerint (env
var → `.alespec-secrets/` → `.alespec-env/sonar.env`), végül a
`sonar-project.properties`; a kulcs ciklusonként külön (`<kulcs>-cycle-NN`). A CI-mező
`remote` ágán minden a CI környezetéből jön (`SONAR_HOST_URL`, `SONAR_PROJECT_KEY`,
`SONAR_TOKEN`, `SONAR_ORGANIZATION`), a kulcs ÁLLANDÓ, és a kapu a PR Quality Gate-jét
kérdezi (`pullRequest=<AS_PR_ID>`). A markdownból címet és kulcsot nem olvas; `remote`
módban a token kötelező.

A `--out <fájl>` megadásakor markdown összefoglalót is ír (a kör-mappába
`sonar-report.md` néven) — így a TR3 bizonyíték is megvan, LLM nélkül.
"""
import argparse
import base64
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from lang_keys import fld, sec, ui
from secrets_env import load_secrets
from sonar_common import (ci_missing_message, ci_scope, cycle_token, effective_mode,
                          local_mode_warnings, read_mode, run_target)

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
    from sonar_common import project_key_for
    return project_key_for(key, cycle)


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


def _force_utf8_output():
    """Windows-kompatibilitás: a konzol örökölt kódlapja (cp852 / cp1250 / cp1252)
    nem tudja megjeleníteni a kimenet tipográfiai és ékezetes karaktereit (✓, ✗, —, ő),
    és a `print()` ilyenkor `UnicodeEncodeError`-t dob. Ez azért veszélyes, mert a
    kivétel AZUTÁN keletkezne, hogy a szkript a fájlműveletet már elvégezte: a hívó
    ágens hibás kilépő kódot látna egy sikeres művelet után. Ezért a kimenetet
    UTF-8-ra kapcsoljuk, hibatűrő módban (Python 3.7+; régebbin csendben kimarad)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

def main():
    _force_utf8_output()
    load_secrets()
    parser = argparse.ArgumentParser(description=ui("sg_h_desc"))
    parser.add_argument("--url", default=None)
    parser.add_argument("--project-key", default=None)
    parser.add_argument("--token", default=None)
    parser.add_argument("--ci", action="store_true", help=ui("sqc_h_ci"))
    parser.add_argument("--branch", default=None)
    parser.add_argument("--cycle", default=None,
                        help=ui("sg_h159"))
    parser.add_argument("--conventions", default="conventions.md")
    parser.add_argument("--repo", default=".")
    parser.add_argument("--out", default=None, help=ui("sg_h160"))
    parser.add_argument("--wait", type=int, default=120,
                        help=ui("sg_h161"))
    parser.add_argument("--max-issues", type=int, default=50)
    parser.add_argument("--fail-on", default=None,
                        help=ui("sg_h162"))
    args = parser.parse_args()

    mode, field, mode_err = effective_mode(args.conventions, ci=args.ci)
    if not mode and not mode_err:
        # a kapu hívása maga mondja, hogy Sonar-réteg kell — a hiányzó szakasz itt hiba
        _, mode_err = read_mode(args.conventions, strict=True)
    if mode_err:
        print(ui("sg_error_prefix") + mode_err, file=sys.stderr)
        return 2
    for warning in local_mode_warnings(args.conventions):
        print(warning, file=sys.stderr)
    if mode == "none":
        print(ui("sg_skipped", v1=field))
        if args.out:
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out).write_text(ui("sg_skipped_report", v1=field), encoding="utf-8")
        print(f"VERDICT: SKIPPED — {field}: none")
        return 0

    in_ci = ci_scope(args.ci)
    ci_remote = mode == "remote" and in_ci
    cycle = cycle_token(args.cycle, args.out)
    if not cycle and not ci_remote:
        print(ui("sg_no_cycle", v1=field, mode=mode), file=sys.stderr)
        return 2
    # A futás célja: a ciklus-mező ágán a `.alespec-env/` (a betöltési sorrend szerint), a
    # CI `remote` ágán csak a környezet; a `--url` / `--project-key` / `--token` felülírja.
    target = run_target(args.conventions, mode, in_ci, cycle)
    if ci_remote:
        missing = [n for n in target["missing"] if not n.startswith("AS_")]
        if missing and not (args.url and args.project_key and args.token):
            print(ui("sg_error_prefix") + ci_missing_message(missing), file=sys.stderr)
            return 2
        if not (target["pr"] or {}).get("AS_PR_ID"):
            print(ui("sg_no_pr", v1=field), file=sys.stderr)
            return 2
    url = args.url or target["url"]
    key = args.project_key or target["key"]
    if not (url and key) and not ci_remote:
        p_url, p_key = from_properties(args.repo)
        url = url or p_url
        key = key or (p_key and cycle_key(p_key, cycle))
    token = args.token or target["token"]
    if mode == "remote" and not token:
        print(ui("sg_no_token", v1=field), file=sys.stderr)
        return 2
    args.token = token
    if not url or not key:
        print(ui("sg_no_address"), file=sys.stderr)
        return 2

    wait_for_analysis(url, key, args.token, args.wait)
    params = {"projectKey": key}
    pr_id = (target["pr"] or {}).get("AS_PR_ID") if ci_remote else None
    if pr_id:
        params["pullRequest"] = pr_id
    elif args.branch:
        params["branch"] = args.branch
    try:
        qg = api_get(url, "/api/qualitygates/project_status", params, args.token)
    except urllib.error.HTTPError as e:
        print(ui("sg_api_code", code=e.code, reason=e.reason), file=sys.stderr)
        return 2
    except Exception as e:
        print(ui("sg_api_unreachable", e=e), file=sys.stderr)
        return 2

    status = qg.get("projectStatus", {}).get("status", "NONE")
    conditions = qg.get("projectStatus", {}).get("conditions", [])
    failed = [c for c in conditions if c.get("status") == "ERROR"]

    iparams = {"componentKeys": key, "resolved": "false", "ps": str(args.max_issues),
               "severities": ",".join(ALL_SEVERITIES)}
    if pr_id:
        iparams["pullRequest"] = pr_id
    elif args.branch:
        iparams["branch"] = args.branch
    if target.get("organization"):
        iparams["organization"] = target["organization"]
    try:
        data = api_get(url, "/api/issues/search", iparams, args.token)
        issues = data.get("issues", [])
        facets_total = data.get("total", len(issues))
    except Exception as e:
        print(ui("sg_findings_failed", e=e),
              file=sys.stderr)
        issues, facets_total = [], 0

    counts = {sev: sum(1 for i in issues if i.get("severity") == sev) for sev in ALL_SEVERITIES}
    blocking = [i for i in issues if i.get("severity") in BLOCKING]

    print(f"Sonar Quality Gate — {key}" + (f" (pull request: {pr_id})" if pr_id else
                                            f" (branch: {args.branch})" if args.branch else ""))
    print(ui("sg_qg_status", status=status))
    print("  Findingek: " + ", ".join(f"{s}={counts[s]}" for s in ALL_SEVERITIES)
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

    if args.out:
        write_report(args.out, status, failed, counts, issues, key)
        print(f"  Riport: {args.out}")

    if status == "OK":
        # A Quality Gate tipikusan CSAK az új kódot méri, ezért egy örökölt (vagy
        # baseline nélküli első elemzésből származó) BLOCKER mellett is OK lehet.
        # A --fail-on ezt a rést zárja be, ha a projekt így akarja.
        if args.fail_on:
            wanted = {s.strip().upper() for s in args.fail_on.split(",") if s.strip()}
            hits = [i for i in issues if i.get("severity") in wanted]
            if hits:
                print(ui("sg_verdict_severity", v1=len(hits), v2='/'.join(sorted(wanted))))
                return 1
        print("VERDICT: PASS")
        return 0
    if blocking:
        print(ui("sg_verdict_finding"))
        return 1
    print(ui("sg_verdict_threshold"))
    return 3


if __name__ == "__main__":
    sys.exit(main())
