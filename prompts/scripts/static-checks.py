#!/usr/bin/env python3
"""A statikus és biztonsági ellenőrzések futtatása a `conventions.md` listájából —
determinisztikusan, egy forrásból, a fejlesztő gépén és a PR körében is.

Miért kell: a validálás statikus lépése (a Sonar-elemzés indítása, lint, típus-
ellenőrzés, függőség- és titok-szkenner) ugyanazt kell, hogy futtassa helyben és
a CI-ben. Ha a parancsot a pipeline adja, vagy az ágens a leírásból rakja össze, a
két futás csendben eltér. Ezért a lista a `conventions.md` egy szekciójában él,
soronként a parancs SZÓ SZERINT, és ez a script futtatja — a pipeline csak a
környezetet adja (futtatókép, hálózat, titkok env varban).

A szekció várt alakja (a fejléc szövege nem számít, az OSZLOPSORREND igen):

  ## Statikus és biztonsági ellenőrzések

  | Ellenőrzés | Parancs | Bukás | Fázis |
  |---|---|---|---|
  | sonar | `sonar-scanner -Dsonar.projectKey=shop` | `sonar-gate.py` küszöbei | validate |
  | lint | `npm run lint` | kilépő kód ≠ 0 | implement, validate |
  | semgrep | `podman run --rm -v .:/src semgrep/semgrep semgrep --sarif -o {round}/semgrep.sarif` | `sarif: {round}/semgrep.sarif ≥ high` | validate |

  · A `Fázis` oszlop (`implement`, `validate`, vesszős felsorolás) mondja meg, melyik
    fázis futtatja a sort: a `06` a fázis végén `--phase implement`-tel (csak gyors,
    szerver nélküli ellenőrzés), a validálás `--phase validate`-tel. A `sonar` sor csak
    `validate` lehet (`implement` értékkel `exit 2`). A RÉGI, háromoszlopos tábla
    minden sora `validate` (figyelmeztetéssel).
  · `sarif: <fájl> ≥ <súlyosság>` a `Bukás` cellában: a script a SARIF-ot dolgozza
    fel — a küszöb feletti találat tételenként (szabály, fájl:sor, súlyosság) a kör
    bukott eleme, a küszöb alatti csak a riportba kerül. A súlyosság a SARIF
    `security-severity` tulajdonságából (≥ 9 critical · ≥ 7 high · ≥ 4 medium · > 0
    low), ha nincs, a `level`-ből (`error` high · `warning` medium · `note` low).

  · A `Bukás` cellában a `sonar-gate` szó azt jelenti: a sor egy elemzés
    INDÍTÁSA, a minőségi ítéletet a `sonar-gate.py` adja utána. Ha ennek a
    sornak a parancsa nem nulla kóddal tér vissza, az elemzés el sem indult —
    ez környezeti hiba, nem a kód bukása (exit 4).
  · Minden más sorban a nem nulla kilépő kód a kör bukott eleme
    (`static: <ellenőrzés>`), amit a javító hurok javíthat (exit 1).
  · A parancsban a `{round}` helyőrző a kör mappája (repó-gyökér bázisú
    útvonal) — oda írhat riportot; a `{cycle}` a ciklus (`cycle-NN`).
  · A `sonar` sor címe és kulcsa a `{sonar_url}` és a `{sonar_key}` helyőrző: a script a
    futás effektív Sonar-módja szerint tölti ki (`sonar_common.run_target`) — `local`:
    `http://127.0.0.1:<SONAR_PORT>` és `<projekt-kulcs>-cycle-NN`; a ciklus `remote`-ja: a
    `.alespec-env/` címe és `<projekt-kulcs>-cycle-NN`; a CI `remote`-ja: a környezet
    `SONAR_HOST_URL`-je és ÁLLANDÓ `SONAR_PROJECT_KEY`-e. Kitöltetlen helyőrző (hiányzó
    adat) → `exit 2` a változó nevével, a parancs nem fut. Ha a `SONAR_ORGANIZATION` be
    van állítva (`remote`), a parancs a `-Dsonar.organization` kapcsolót is kapja.
  · Melyik mező érvényes: a futás effektív módja (`sonar_common.effective_mode`) — a
    központi CI-ben (`AS_CI_RUN=1`, `--ci`, a CI-belépő `AS_SONAR_SCOPE=ci`-je) a
    `Sonar mode in CI`, minden más futásban (a fejlesztő gépén futó PR-kör is) a
    `Sonar mode in cycle`. A CI-mező hiánya vagy `undecided` értéke a CI-ben `exit 2`.
  · Effektív `none` esetén a `sonar-gate` sor kimarad (és ezt kiírja).
  · Effektív `local` esetén a `sonar` sor előtt a script a keret saját, címkés
    konténerét indítja (ha nincs, létrehozza tartós kötettel, `127.0.0.1`-re kötve; ha
    leállt, `start`), megnézi a token nélküli hozzáférést, a scanner-parancshoz fűzi a
    `-Dsonar.scm.disabled=true` és a rögzített `sonar.projectVersion` kapcsolót, és ha a
    ciklus kulcsa még nincs a szerveren, előbb egy alap-scant futtat a ciklus kiinduló
    állapotán (önálló helyi klónban). A konténert a validálás végén a
    `sonar_common.py stop-local` állítja le (csak ha ez a futás indította). A konténer-
    futtató hiánya, a sikertelen indítás vagy a hitelesítést követelő konténer `exit 4`.
  · A ciklus `remote` módjában a szervert nem a keret kezeli: ha a címe a helyi gépre
    mutat, és nem érhető el, `exit 4` — az elindításáról a felhasználó dönt.
  · A CI `remote` módjában nincs konténer és nincs alap-scan: minden adat a CI
    környezetéből jön (a `.alespec-env/` és a `.alespec-secrets/` itt nem számít), és az
    elemzés PR-elemzés — a parancs a `-Dsonar.pullrequest.key/branch/base` kapcsolókat kapja
    (`AS_PR_ID`, `AS_HEAD_REF`, `AS_BASE_REF`). A hiányzó változó `exit 2` a nevével; ha a
    szerver a PR-elemzést elutasítja, a scanner bukása `exit 4`.
  · Üres tábla (vagy egy `—` sor) = a projekt kimondta, hogy nincs ilyen
    ellenőrzése: exit 0.

Kimenet: soronként az ellenőrzés neve, a parancs, a kilépő kód és az ítélet; a
`--round-dir` mappába `static-checks.json` és ellenőrzésenként egy
`static-<név>.log` kerül (a nyers kimenet NEM kerül a hívó kontextusába).

Kilépő kód: 0 = minden ellenőrzés zöld (az elemzések elindultak)
            1 = legalább egy ellenőrzés bukott (javítható)
            2 = használati hiba, a `conventions.md`-ben nincs ilyen szekció, vagy
                egy sorában sablon-helyőrző áll (a projekt-konvenció hiánya: a
                `00` sablonja szerint pótolandó)
            4 = egy elemzés el sem indult (környezeti hiba — nem javítható a kódban)
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import os

from lang_keys import fld, sec, ui
from secrets_env import load_secrets
from sonar_common import (base_scan, check_reachable, ci_missing_message, ci_scope, cycle_token,
                          effective_mode, ensure_local_server, is_local_url, local_scan_command,
                          missing_ci_settings, project_exists, project_key_for, read_mode,
                          run_target, scan_command, settings)

SEP_RE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
EMPTY = {"", "-", "–", "—", "n/a", "nincs", "none"}
PHASES = ("implement", "validate")
SARIF_RE = re.compile(r"sarif:\s*`?([^`≥>]+?)`?\s*(?:≥|>=)\s*([A-Za-z]+)", re.IGNORECASE)
SEVERITIES = ("info", "low", "medium", "high", "critical")


def sarif_rule(failure):
    """(fájl, küszöb) a `sarif: <fájl> ≥ <súlyosság>` alakból, vagy None."""
    m = SARIF_RE.search(failure or "")
    if not m or m.group(2).lower() not in SEVERITIES:
        return None
    return m.group(1).strip(), m.group(2).lower()


def _severity(result, rules):
    props = result.get("properties") or {}
    rule = rules.get(result.get("ruleId"), {})
    score = props.get("security-severity") or (rule.get("properties") or {}).get("security-severity")
    try:
        score = float(score) if score is not None else None
    except (TypeError, ValueError):
        score = None
    if score is not None:
        return ("critical" if score >= 9 else "high" if score >= 7 else
                "medium" if score >= 4 else "low" if score > 0 else "info")
    level = (result.get("level") or (rule.get("defaultConfiguration") or {}).get("level")
             or "warning").lower()
    return {"error": "high", "warning": "medium", "note": "low", "none": "info"}.get(level, "medium")


def sarif_findings(path):
    """[(szabály, fájl:sor, súlyosság, üzenet)] egy SARIF-fájlból; None, ha nem olvasható."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    out = []
    for run in data.get("runs", []) or []:
        rules = {r.get("id"): r for r in (((run.get("tool") or {}).get("driver") or {})
                                          .get("rules") or [])}
        for res in run.get("results", []) or []:
            loc = ((res.get("locations") or [{}])[0].get("physicalLocation") or {})
            uri = (loc.get("artifactLocation") or {}).get("uri", "?")
            line = (loc.get("region") or {}).get("startLine", "?")
            msg = ((res.get("message") or {}).get("text") or "").strip().splitlines()
            out.append((res.get("ruleId") or "?", f"{uri}:{line}", _severity(res, rules),
                        (msg[0] if msg else "")[:120]))
    return out


def row_phases(raw):
    """A `Fázis` cella → a fázisok listája; None, ha ismeretlen érték van benne."""
    parts = [p for p in re.split(r"[,;/+ ]+", (raw or "").strip().strip("`*").lower()) if p]
    if not parts:
        return None
    return parts if all(p in PHASES for p in parts) else None


def parse_checks(conventions_text):
    """[{name, command, sonar, failure, phases, legacy}] a szekció táblájából, vagy None,
    ha nincs szekció. A háromoszlopos (régi) tábla sora `validate`, `legacy=True`."""
    title = sec("cv_static_checks")
    m = re.search(r"^##\s+" + re.escape(title) + r"\s*$", conventions_text,
                  re.MULTILINE | re.IGNORECASE)
    if not m:
        return None
    tail = conventions_text[m.end():]
    nxt = re.search(r"^##\s", tail, re.MULTILINE)
    lines = (tail[:nxt.start()] if nxt else tail).splitlines()
    rows, in_table = [], False
    for line in lines:
        if SEP_RE.match(line):
            in_table = True
            continue
        if not in_table or not line.strip().startswith("|"):
            if in_table and line.strip() and not line.strip().startswith("|"):
                in_table = False
            continue
        cells = [c.replace("\\|", "|").strip()
                 for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        legacy = len(cells) < 4
        while len(cells) < 4:
            cells.append("")
        name, command, failure, phase_raw = cells[0].strip("`* "), cells[1], cells[2], cells[3]
        command = command.strip()
        if command.startswith("`") and command.endswith("`"):
            command = command[1:-1].strip()
        if name.lower() in EMPTY or command.lower() in EMPTY:
            continue
        rows.append({"name": name, "command": command, "failure": failure,
                     "sonar": "sonar-gate" in failure.lower(),
                     "phases": ["validate"] if legacy else row_phases(phase_raw),
                     "phase_raw": phase_raw, "legacy": legacy})
    return rows


def slug(name):
    return re.sub(r"[^\w.-]+", "-", name.strip().lower()).strip("-") or "check"


def _force_utf8_output():
    """Windows-kompatibilitás: UTF-8 kimenet, hibatűrő módban."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main():
    _force_utf8_output()
    load_secrets()  # a scanner gyermekfolyamatként örökli az env varokat
    ap = argparse.ArgumentParser(description=ui("stc_h163"))
    ap.add_argument("--conventions", default="conventions.md")
    ap.add_argument("--round-dir", required=True,
                    help=ui("stc_h164"))
    ap.add_argument("--only", action="append", default=[],
                    help=ui("stc_h165"))
    ap.add_argument("--cycle", default=None,
                    help=ui("stc_h166"))
    ap.add_argument("--timeout", type=int, default=1800, help=ui("stc_h167"))
    ap.add_argument("--phase", choices=PHASES, default="validate",
                    help=ui("stc_h168"))
    ap.add_argument("--ci", action="store_true",
                    help=ui("stc_h169"))
    args = ap.parse_args()

    conv = Path(args.conventions)
    if not conv.is_file():
        print(ui("stc_no_file", conv=conv), file=sys.stderr)
        return 2
    text = conv.read_text(encoding="utf-8")
    # A statikus és biztonsági ellenőrzések a projekt magja: `undecided` nem állhat itt —
    # csendben üres listának venni egy zöld, semmit nem ellenőrző lépés lenne.
    from doc_parsers import section_body
    if any(re.match(r"^\s*`?undecided`?\s*$", line, re.IGNORECASE)
           for line in section_body(text, sec('cv_static_checks')).splitlines()):
        print(ui("stc_core_undecided", v1=sec('cv_static_checks')), file=sys.stderr)
        return 2
    checks = parse_checks(text)
    if checks is None:
        print(ui("stc_no_section", conv=conv, v1=sec('cv_static_checks')),
              file=sys.stderr)
        return 2
    placeholders = [c["name"] for c in checks if re.fullmatch(r"<[^<>]*>", c["command"])]
    if placeholders:
        print(ui("stc_unfilled_row")
              + ", ".join(placeholders) + ui("stc_unfilled_row_tail"),
              file=sys.stderr)
        return 2
    bad_phase = [c["name"] for c in checks if c["phases"] is None]
    if bad_phase:
        print(ui("stc_bad_phase") + ", ".join(bad_phase)
              + ui("stc_bad_phase_tail"), file=sys.stderr)
        return 2
    sonar_impl = [c["name"] for c in checks if c["sonar"] and "implement" in c["phases"]]
    if sonar_impl:
        print(ui("stc_sonar_implement") + ", ".join(sonar_impl)
              + ui("stc_sonar_implement_tail"),
              file=sys.stderr)
        return 2
    legacy = [c["name"] for c in checks if c["legacy"]]
    if legacy:
        print(ui("stc_three_columns"), file=sys.stderr)
    checks = [c for c in checks if args.phase in c["phases"]]
    if args.only:
        wanted = {o.strip().lower() for o in args.only}
        unknown = wanted - {c["name"].lower() for c in checks}
        if unknown:
            print(ui("stc_no_such_check") + ", ".join(sorted(unknown)),
                  file=sys.stderr)
            return 2
        checks = [c for c in checks if c["name"].lower() in wanted]
    if not checks:
        print(ui("stc_no_phase_checks", v1=sec('cv_static_checks'), phase=args.phase))
        return 0

    round_dir = Path(args.round_dir)
    round_dir.mkdir(parents=True, exist_ok=True)
    cycle = cycle_token(args.cycle, round_dir.as_posix())
    has_sonar = any(c["sonar"] for c in checks)
    in_ci = ci_scope(args.ci)
    mode, field, mode_err = effective_mode(conv, ci=args.ci)
    if not mode and not mode_err and has_sonar:
        # van Sonar-ellenőrzés, de nincs Sonar-szakasz — a hiányzó szakasz itt hiba
        _, mode_err = read_mode(conv, strict=True)
    if mode_err and has_sonar:
        print(ui("stc_error_prefix") + mode_err, file=sys.stderr)
        return 2
    if has_sonar and mode == "remote" and in_ci:
        # a CI `remote` ága: minden a CI környezetéből — a hiányzó változó a nevével áll meg
        missing = missing_ci_settings()
        if missing:
            print(ui("stc_error_prefix") + ci_missing_message(missing), file=sys.stderr)
            return 2
        # a beírt cím vagy kulcs a parancsban (a helyőrző előtti alak) itt a rossz szerverre
        # elemezne — a `.alespec-env/` `127.0.0.1`-e nem kerülhet a CI parancsába
        fixed = [c["name"] for c in checks if c["sonar"] and any(
            prop in c["command"] and ph not in c["command"]
            for prop, ph in (("sonar.host.url", "{sonar_url}"), ("sonar.projectKey", "{sonar_key}")))]
        if fixed:
            print(ui("stc_hardcoded_target", v1=field, names=", ".join(fixed)), file=sys.stderr)
            return 2
    if mode == "none":
        skipped = [c["name"] for c in checks if c["sonar"]]
        for name in skipped:
            print(ui("stc_skipped", name=name, v1=field))
        checks = [c for c in checks if not c["sonar"]]
        if not checks:
            return 0
    elif mode == "local" and any(c["sonar"] for c in checks):
        ok, msg = ensure_local_server(conv)
        if not ok:
            print(ui("stc_env_error", msg=msg), file=sys.stderr)
            print(ui("stc_local_sonar_down"))
            return 4
        print(f"· {msg}")
    elif mode == "remote" and any(c["sonar"] for c in checks):
        st = settings(conv, "remote")
        if st["url"] and is_local_url(st["url"]):
            ok, msg = check_reachable(st["url"], st["key"], st["token"])
            if not ok:
                # a felhasználó kezelte helyi Sonar: nem a keret indítja — rákérdezés, nem magától
                print(ui("stc_remote_local_down", v1=st['url'], msg=msg),
                      file=sys.stderr)
                print(ui("stc_unmanaged_down"))
                return 4
    if any("{cycle}" in c["command"] for c in checks) and not cycle:
        print(ui("stc_no_cycle"),
              file=sys.stderr)
        return 2
    target = None
    if has_sonar and mode in ("local", "remote"):
        target = run_target(conv, mode, in_ci, cycle)
        uses = {ph for c in checks if c["sonar"] for ph in ("{sonar_url}", "{sonar_key}") if ph in c["command"]}
        pr_missing = [n for n in target["missing"] if n.startswith("AS_")]
        if "{sonar_key}" in uses and not cycle and not (mode == "remote" and in_ci):
            print(ui("stc_no_cycle"), file=sys.stderr)
            return 2
        need = [n for n in target["missing"] if not n.startswith("AS_")] if uses else []
        if need or pr_missing:
            print(ui("stc_target_missing", v1=field, mode=mode,
                     names=", ".join(f"`{n}`" for n in need + pr_missing)), file=sys.stderr)
            return 2
    results, failed, not_started, failed_items = [], [], [], []
    for c in checks:
        cmd = c["command"].replace("{round}", round_dir.as_posix()).replace("{cycle}", cycle or "{cycle}")
        if c["sonar"] and target:
            cmd = scan_command(cmd, target)
        log = round_dir / f"static-{slug(c['name'])}.log"
        if c["sonar"] and mode == "local":
            # a `local`-scan: SCM-dátum nélkül, rögzített verzióval — és a ciklus első
            # elemzése előtt egy alap-scan a ciklus kiinduló állapotán (önálló klónban)
            cmd = local_scan_command(cmd, cycle)
            st = settings(conv, "local")
            km = re.search(r"sonar\.projectKey=(\S+)", cmd)
            key = km.group(1).strip("'\"") if km else project_key_for(st["key"], cycle)
            try:
                known = project_exists(st["url"], key)
            except Exception:
                known = True
            if not known:
                ok, msg = base_scan(cmd, Path.cwd(), log=print, timeout=args.timeout)
                if not ok:
                    log.write_text(msg + "\n", encoding="utf-8")
                    results.append({"name": c["name"], "command": cmd, "exit": 4, "analysis": True,
                                    "log": log.as_posix(),
                                    "verdict": ui("stc_d_base_scan", msg=msg)})
                    not_started.append(c["name"])
                    print(f"- {c['name']}: alap-scan → ✗ {msg}")
                    continue
                print(f"· {msg}")
        try:
            proc = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", timeout=args.timeout)
            code, out = proc.returncode, (proc.stdout or "") + (proc.stderr or "")
        except subprocess.TimeoutExpired:
            code, out = 124, ui("stc_c193", timeout=args.timeout)
        log.write_text(out, encoding="utf-8")
        sarif = sarif_rule(c["failure"])
        if sarif and not c["sonar"]:
            sarif_path = Path(sarif[0].replace("{round}", round_dir.as_posix())
                              .replace("{cycle}", cycle or "{cycle}"))
            found = sarif_findings(sarif_path)
            if found is None:
                verdict = (ui("stc_c194", v1=sarif_path.as_posix(), code=code))
                not_started.append(c["name"])
            else:
                limit = SEVERITIES.index(sarif[1])
                above = [f for f in found if SEVERITIES.index(f[2]) >= limit]
                below = [f for f in found if SEVERITIES.index(f[2]) < limit]
                if above:
                    verdict = (ui("stc_c197", v1=len(above), v2=sarif[1], v3=len(below)))
                    for rule, where, sev, msg in above:
                        failed_items.append(f"static: {c['name']}: {rule} {where} ({sev})")
                    failed.append(c["name"])
                else:
                    verdict = ui("stc_c198", v1=sarif[1], v2=len(below))
                results.append({"name": c["name"], "command": cmd, "exit": code,
                                "analysis": False, "log": log.as_posix(), "verdict": verdict,
                                "sarif": sarif_path.as_posix(), "threshold": sarif[1],
                                "findings": [{"rule": r, "where": w, "severity": sv, "message": m}
                                             for r, w, sv, m in found]})
                print(ui("stc_row", v1=c['name'], cmd=cmd, verdict=verdict, v2=log.as_posix()))
                for rule, where, sev, msg in above:
                    print(f"    ✗ {rule} {where} ({sev}) {msg}")
                continue
            results.append({"name": c["name"], "command": cmd, "exit": code, "analysis": False,
                            "log": log.as_posix(), "verdict": verdict})
            print(ui("stc_row", v1=c['name'], cmd=cmd, verdict=verdict, v2=log.as_posix()))
            continue
        if code == 0:
            verdict = ui("stc_c191") if c["sonar"] else ui("stc_c192")
        elif c["sonar"]:
            verdict = ui("stc_c195", code=code)
            not_started.append(c["name"])
        else:
            verdict = ui("stc_c196", code=code)
            failed.append(c["name"])
        results.append({"name": c["name"], "command": cmd, "exit": code,
                        "analysis": c["sonar"], "log": log.as_posix(), "verdict": verdict})
        print(ui("stc_row", v1=c['name'], cmd=cmd, verdict=verdict, v2=log.as_posix()))

    (round_dir / "static-checks.json").write_text(
        json.dumps({"results": results}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sarif_names = {r["name"] for r in results if r.get("sarif")}
    for name in failed:
        if name not in sarif_names:
            print(f"failure-counter --failed-item: \"static: {name}\"")
    for item in failed_items:
        print(f"failure-counter --failed-item: \"{item}\"")
    if not_started:
        print(ui("stc_not_started") + ", ".join(not_started)
              + ui("stc_env_failure"))
        return 4
    if failed:
        print(ui("stc_failed") + ", ".join(failed))
        return 1
    print(ui("stc_result_ok"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
