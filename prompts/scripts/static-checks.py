#!/usr/bin/env python3
"""A gyors statikus ellenőrzések futtatása a `conventions.md` táblájából — az `implement`
fázis végén (a `06`, a `small-change`, a `quick-flow` és a javító önellenőrzése).

**Átmeneti szerep.** A statikus tábla `implement` fázisú sorai (gyors, szerver nélküli
ellenőrzés: lint, típus-ellenőrzés, gyors titok-szkenner) itt futnak, amíg az
`after_implement` / `implement_check` plugin-pont el nem készül. A validálás ellenőrzései
(a kódelemzés, a nehéz szkennerek, egy lint a validálásban) plugin-példányok a
`validate_scan` ponton (`plugin-run.py`, `.alespec-plugins/<NN>-<név>/config.json`) — a
táblában `validate` fázisú sor és `plugin:` sor nem állhat.

A szekció várt alakja (a fejléc szövege nem számít, az OSZLOPSORREND igen):

  ## Statikus és biztonsági ellenőrzések

  | Ellenőrzés | Parancs | Bukás | Fázis |
  |---|---|---|---|
  | lint | `npm run lint` | kilépő kód ≠ 0 | implement |

  · A nem nulla kilépő kód a sor bukott tétele (`static: <ellenőrzés>`).
  · A parancsban a `{round}` helyőrző a kör mappája (repó-gyökér bázisú útvonal); a
    `{cycle}` a ciklus (`cycle-NN`).
  · Üres tábla (vagy egy `—` sor) = a projekt kimondta, hogy nincs ilyen ellenőrzése: exit 0.
  · Egy `validate` fázisú sor figyelmeztetés (nem fut): a helye egy `command` plugin-példány
    (`/as-project-setup plugins`). Egy `plugin:` cella hiba (`exit 2`).

Kimenet: soronként az ellenőrzés neve, a parancs, a kilépő kód és az ítélet; a
`--round-dir` mappába `static-checks.json` és ellenőrzésenként egy `static-<név>.log` kerül
(a nyers kimenet NEM kerül a hívó kontextusába).

Kilépő kód: 0 = minden ellenőrzés zöld · 1 = legalább egy ellenőrzés bukott (javítható) ·
2 = használati hiba, nincs ilyen szekció, sablon-helyőrző vagy `plugin:` sor a táblában ·
4 = egy ellenőrzés el sem indult (időtúllépés — környezeti hiba).
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from lang_keys import sec, ui
from secrets_env import load_secrets
from plugin_loader import cycle_token

SEP_RE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
EMPTY = {"", "-", "–", "—", "n/a", "nincs", "none"}
PHASES = ("implement", "validate")
PLUGIN_RE = re.compile(r"^\s*`?\s*plugin:", re.IGNORECASE)


def row_phases(raw):
    """A `Fázis` cella → a fázisok listája; None, ha ismeretlen érték van benne."""
    parts = [p for p in re.split(r"[,;/+ ]+", (raw or "").strip().strip("`*").lower()) if p]
    if not parts:
        return None
    return parts if all(p in PHASES for p in parts) else None


def parse_checks(conventions_text):
    """[{name, command, failure, phases, plugin, legacy}] a szekció táblájából, vagy None,
    ha nincs szekció. A háromoszlopos (régi) tábla sora `validate`."""
    title = sec("cv_static_checks")
    m = re.search(r"^##\s+" + re.escape(title) + r"\s*$", conventions_text, re.MULTILINE | re.IGNORECASE)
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
        cells = [c.replace("\\|", "|").strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        legacy = len(cells) < 4
        while len(cells) < 4:
            cells.append("")
        name, command, failure, phase_raw = cells[0].strip("`* "), cells[1].strip(), cells[2], cells[3]
        if command.startswith("`") and command.endswith("`"):
            command = command[1:-1].strip()
        if name.lower() in EMPTY or command.lower() in EMPTY:
            continue
        rows.append({"name": name, "command": command, "failure": failure,
                     "plugin": bool(PLUGIN_RE.match(failure or "")),
                     "phases": ["validate"] if legacy else row_phases(phase_raw), "legacy": legacy})
    return rows


def slug(name):
    return re.sub(r"[^\w.-]+", "-", name.strip().lower()).strip("-") or "check"


def run_command(cmd, timeout):
    try:
        proc = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout)
        return proc.returncode, (proc.stdout or "") + (proc.stderr or "")
    except subprocess.TimeoutExpired:
        return None, ui("stc_c193", timeout=timeout)


def main():
    load_secrets()  # a parancs gyermekfolyamatként örökli az env varokat
    ap = argparse.ArgumentParser(description=ui("stc_h163"))
    ap.add_argument("--conventions", default="conventions.md")
    ap.add_argument("--round-dir", required=True, help=ui("stc_h164"))
    ap.add_argument("--only", action="append", default=[], help=ui("stc_h165"))
    ap.add_argument("--cycle", default=None, help=ui("stc_h166"))
    ap.add_argument("--timeout", type=int, default=1800, help=ui("stc_h167"))
    ap.add_argument("--phase", choices=("implement",), default="implement", help=ui("stc_h168"))
    args = ap.parse_args()

    conv = Path(args.conventions)
    if not conv.is_file():
        print(ui("stc_no_file", conv=conv), file=sys.stderr)
        return 2
    text = conv.read_text(encoding="utf-8")
    from doc_parsers import section_body
    if any(re.match(r"^\s*`?undecided`?\s*$", line, re.IGNORECASE)
           for line in section_body(text, sec('cv_static_checks')).splitlines()):
        print(ui("stc_core_undecided", v1=sec('cv_static_checks')), file=sys.stderr)
        return 2
    checks = parse_checks(text)
    if checks is None:
        print(ui("stc_no_section", conv=conv, v1=sec('cv_static_checks')), file=sys.stderr)
        return 2
    placeholders = [c["name"] for c in checks if re.fullmatch(r"<[^<>]*>", c["command"])]
    if placeholders:
        print(ui("stc_unfilled_row") + ", ".join(placeholders) + ui("stc_unfilled_row_tail"), file=sys.stderr)
        return 2
    bad_phase = [c["name"] for c in checks if c["phases"] is None]
    if bad_phase:
        print(ui("stc_bad_phase") + ", ".join(bad_phase) + ui("stc_bad_phase_tail"), file=sys.stderr)
        return 2
    plugin_rows = [c["name"] for c in checks if c["plugin"]]
    if plugin_rows:
        print(ui("stc_plugin_row_gone", names=", ".join(plugin_rows)), file=sys.stderr)
        return 2
    moved = [c["name"] for c in checks if "implement" not in c["phases"]]
    if moved:
        print(ui("stc_validate_row_gone", names=", ".join(moved)), file=sys.stderr)
    checks = [c for c in checks if "implement" in c["phases"]]
    if args.only:
        wanted = {o.strip().lower() for o in args.only}
        unknown = wanted - {c["name"].lower() for c in checks}
        if unknown:
            print(ui("stc_no_such_check") + ", ".join(sorted(unknown)), file=sys.stderr)
            return 2
        checks = [c for c in checks if c["name"].lower() in wanted]
    if not checks:
        print(ui("stc_no_phase_checks", v1=sec('cv_static_checks'), phase="implement"))
        return 0

    round_dir = Path(args.round_dir)
    round_dir.mkdir(parents=True, exist_ok=True)
    cycle = cycle_token(args.cycle, round_dir.as_posix())
    if any("{cycle}" in c["command"] for c in checks) and not cycle:
        print(ui("stc_no_cycle"), file=sys.stderr)
        return 2

    results, failed, not_started = [], [], []
    for c in checks:
        cmd = c["command"].replace("{round}", round_dir.as_posix()).replace("{cycle}", cycle or "{cycle}")
        log = round_dir / f"static-{slug(c['name'])}.log"
        code, out = run_command(cmd, args.timeout)
        log.write_text(out, encoding="utf-8")
        if code is None:
            verdict = ui("stc_timeout_short", timeout=args.timeout)
            not_started.append(c["name"])
        elif code == 0:
            verdict = ui("stc_c192")
        else:
            verdict = ui("stc_c196", code=code)
            failed.append(c["name"])
        results.append({"name": c["name"], "command": cmd, "exit": code, "log": log.as_posix(), "verdict": verdict})
        print(ui("stc_row", v1=c['name'], cmd=cmd, verdict=verdict, v2=log.as_posix()))

    (round_dir / "static-checks.json").write_text(
        json.dumps({"results": results}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name in failed:
        print(f"failure-counter --failed-item: \"static: {name}\"")
    if not_started:
        print(ui("stc_not_started") + ", ".join(not_started) + ui("stc_env_failure"))
        return 4
    if failed:
        print(ui("stc_failed") + ", ".join(failed))
        return 1
    print(ui("stc_result_ok"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
