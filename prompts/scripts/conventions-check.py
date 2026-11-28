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

  conventions-check.py upgrade [--conventions conventions.md] [--json] [--apply]
      A `6`-os formátum tétele egy régebbi `conventions.md`-ben (a `/as-project-setup frissítés`
      táblájához): a jelölő `6`-ra emelése. A régi plugin-tartalmat (a statikus tábla `plugin:` és
      `validate` sorai, a `Kódelemzés` és a Sonar-szakasz) nem vezeti át: a validálás ellenőrzései
      plugin-példányok (`.alespec-plugins/`). Az `--apply` a jóváhagyás után írja; a jelölőt csak
      `5`-ös fájlon emeli (a régebbi formátum többi tételét a `frissítés` maga vezeti át).
        0 = nincs tétel (a fájl már `6`-os), vagy az `--apply` lefutott
        1 = van tétel (`--apply` nélkül)
        2 = nincs `conventions.md`

  conventions-check.py get <mező-kulcs> [--conventions conventions.md]
      Egy kötött mező normalizált értéke egy sorban (például `get merge-type` →
      `merge commit`) — a CI beolvasztó lépése ebből olvas.
        0 = az érték a kimeneten
        1 = a mező hiányzik, nincs kitöltve, vagy az értéke nem megengedett (a hiba sorával)
        2 = ismeretlen mező-kulcs

  A mező-kulcsok: provider, merge-type, pr-submission, sdd-mode, skip-pr-validation,
  issue-target, deploy-state, trial-deploy-state, trial-deploy-mode,
  dev-deploy-validate, dev-deploy-route, https-everywhere. A `values` a
  `## Telepítést érintő változások` feltétel-táblájának sorait is méri (üres sor, ismeretlen fajta
  vagy `config` érték), és az opcionális `## Tesztelési segédkód` tábláját (üres `Glob` cella, abszolút
  út, `..`-t tartalmazó minta, ismétlődő sor; a hiányzó szakasz nem hiba). A plugin-példányok beállítását a példány `check`-je méri
  (`plugin-run.py --check <példány>`).

A `--conventions` alapja: a git gyökér `conventions.md`-je, git nélkül a munkakönyvtáré.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from lang_keys import fld, ui  # noqa: E402
from doc_parsers import (BOUND_FIELDS, CONVENTIONS_FORMAT, bound_error_line, bound_field_errors,  # noqa: E402
                         bound_field_value, format_marker, support_code_errors)

_HERE = Path(__file__).resolve().parent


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
    if errors is not None:
        errors = errors + support_code_errors(Path(path).read_text(encoding="utf-8"))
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


# ── a `6`-os formátum tétele (`upgrade`) ────────────────────────────────────────
def upgrade_items(text):
    """A `6`-os formátum tétele: a jelölő. {"items": […], "format": a mostani jelölő}."""
    items = []
    marker = format_marker(text)
    if marker is None or marker < CONVENTIONS_FORMAT:
        items.append({"what": "marker", "found": marker, "new": CONVENTIONS_FORMAT})
    return {"items": items, "format": marker}


def apply_upgrade(text, plan):
    """A jelölő csak az előző formátumról (`CONVENTIONS_FORMAT - 1`)."""
    if plan["format"] == CONVENTIONS_FORMAT - 1:
        text = re.sub(r"(\*\*" + re.escape(fld("f_conventions_format")) + r":\*\*[ \t]*`?)\d+",
                      lambda m: m.group(1) + str(CONVENTIONS_FORMAT), text, count=1)
    return text


def cmd_upgrade(args):
    path = conventions_path(args.conventions)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        print(ui("cc_no_conventions", path=path), file=sys.stderr)
        return 2
    plan = upgrade_items(text)
    if args.json and not args.apply:
        print(json.dumps(dict(plan, conventions=str(path)), ensure_ascii=False, indent=2))
        return 1 if plan["items"] else 0
    if not plan["items"]:
        print(ui("cc_up_none", n=CONVENTIONS_FORMAT))
        return 0
    if not args.apply:
        print(ui("cc_up_items", n=len(plan["items"]), v=CONVENTIONS_FORMAT))
        for it in plan["items"]:
            print("  - " + _upgrade_line(it))
        return 1
    path.write_text(apply_upgrade(text, plan), encoding="utf-8")
    for it in plan["items"]:
        print("  ✓ " + _upgrade_line(it))
    if plan["format"] not in (None, CONVENTIONS_FORMAT - 1) and plan["format"] < CONVENTIONS_FORMAT:
        print(ui("cc_up_older", v=plan["format"]))
    return 0


def _upgrade_line(it):
    return ui("cc_up_marker", found=it["found"] if it["found"] is not None else "—", new=it["new"])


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
    u = sub.add_parser("upgrade", help=ui("cc_h_upgrade"))
    u.add_argument("--conventions", help=ui("cc_h_conventions"))
    u.add_argument("--json", action="store_true", help=ui("cc_h_json"))
    u.add_argument("--apply", action="store_true", help=ui("cc_h_apply"))
    args = ap.parse_args()
    return {"values": cmd_values, "get": cmd_get, "upgrade": cmd_upgrade}[args.mode](args)


if __name__ == "__main__":
    sys.exit(main())
