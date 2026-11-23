#!/usr/bin/env python3
"""A `conventions.md` kötött értékű mezőinek ellenőrzése és olvasása — LLM nélkül.

Miért kell: egy kötött mezőbe írt magyarázó farok (`Merge típusa: merge commit, hogy …`)
a keret olvasóinál háromféleképpen csúszott el (hiba, csendes félreértés, az első szó), és
a hiba egy PR-kör végén, a beolvasztásnál derült ki. A szabály egy helyen él
(`doc_parsers.BOUND_FIELDS`): a mezőben csak az érték áll (legfeljebb a sablon saját
`_(…)_` súgójával), a megjegyzés a mező alatti külön sorba kerül. Ugyanezt méri a fázis
belépője (`main-ahead-check.py`) és a CI-belépő formátum-próbája.

Használat:

  conventions-check.py values [--conventions conventions.md] [--json]
      A teljes fájl kötött mezői. Hibánál mezőnként egy sor: a hely (`conventions.md:<sor>`),
      a mező és a szakasz, a talált érték, a megengedett készlet, a javasolt érték (ha a
      talált szöveg egy megengedett értékkel kezdődik) és a pótlás parancsa
      (`/as-project-setup <szakasz>`). A `--json` ugyanezt gépi alakban adja — a
      `/as-project-setup` lezárása és a `frissítés` táblája ebből épül.
        0 = minden kötött mező értéke megengedett
        1 = legalább egy mező értéke nem megengedett
        2 = nincs `conventions.md`

  conventions-check.py get <mező-kulcs> [--conventions conventions.md]
      Egy kötött mező normalizált értéke egy sorban (például `get merge-type` →
      `merge commit`) — a CI beolvasztó lépése ebből olvas.
        0 = az érték a kimeneten
        1 = a mező hiányzik, nincs kitöltve, vagy az értéke nem megengedett (a hiba sorával)
        2 = ismeretlen mező-kulcs

  A mező-kulcsok: provider, merge-type, pr-submission, sdd-mode, skip-pr-validation,
  notification-channel, issue-target, deploy-state, trial-deploy-state, trial-deploy-mode,
  dev-deploy-validate, dev-deploy-route, https-everywhere. A `values` a
  `## Telepítést érintő változások` feltétel-táblájának sorait is méri (üres sor, ismeretlen fajta
  vagy `config` érték). A bekötött pluginok mezőit (a Sonarét is) a plugin `check` hookja méri
  (`static-checks.py --check`).

A `--conventions` alapja: a git gyökér `conventions.md`-je, git nélkül a munkakönyvtáré.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from lang_keys import ui  # noqa: E402
from doc_parsers import BOUND_FIELDS, bound_error_line, bound_field_errors, bound_field_value  # noqa: E402


def conventions_path(explicit):
    if explicit:
        return Path(explicit)
    try:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        top = r.stdout.strip() if r.returncode == 0 else ""
    except OSError:
        top = ""
    return (Path(top) if top else Path.cwd()) / "conventions.md"


def cmd_values(args):
    path = conventions_path(args.conventions)
    errors = bound_field_errors(path)
    if errors is None:
        print(ui("cc_no_conventions", path=path), file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"conventions": str(path), "ok": not errors, "errors": errors},
                         ensure_ascii=False, indent=2))
        return 1 if errors else 0
    if not errors:
        print(ui("cc_values_ok", n=len(BOUND_FIELDS)))
        return 0
    print("⛔ " + ui("cc_values_bad", n=len(errors)))
    for err in errors:
        print("  - " + bound_error_line(err))
    return 1


def cmd_get(args):
    if args.key not in BOUND_FIELDS:
        print(ui("cc_unknown_key", key=args.key, keys=", ".join(BOUND_FIELDS)), file=sys.stderr)
        return 2
    value, err = bound_field_value(args.key, conventions_path(args.conventions))
    if err:
        print(err, file=sys.stderr)
        return 1
    print(value)
    return 0


def main():
    ap = argparse.ArgumentParser(description=ui("cc_h_desc"))
    sub = ap.add_subparsers(dest="mode", required=True)
    v = sub.add_parser("values", help=ui("cc_h_values"))
    v.add_argument("--conventions", help=ui("cc_h_conventions"))
    v.add_argument("--json", action="store_true", help=ui("cc_h_json"))
    g = sub.add_parser("get", help=ui("cc_h_get"))
    g.add_argument("key", help=ui("cc_h_key"))
    g.add_argument("--conventions", help=ui("cc_h_conventions"))
    args = ap.parse_args()
    return cmd_values(args) if args.mode == "values" else cmd_get(args)


if __name__ == "__main__":
    sys.exit(main())
