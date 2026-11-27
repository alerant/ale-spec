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

  A `values` a `## Kódelemzés` szakasz `Kódelemző` mezőjét is méri (a projekt magja): a statikus
  tábla egy vagy több (vesszővel) sorának neve, amelynek `Fázis`-a tartalmazza a `validate`-et,
  és ítélete `plugin: <név>` kódelemző pluginnal (`"analyzer": true`) vagy `sarif: …` — a kilépő
  kódos sor nem kódelemző —, vagy `none — <ki, mikor, miért>` (nem üres indokkal); `undecided`
  nem lehet.

  conventions-check.py upgrade [--conventions conventions.md] [--json] [--apply] [--analyzer <érték>]
      A `6`-os formátum tételei egy régebbi `conventions.md`-ben (a `/as-project-setup frissítés`
      táblájához): a statikus tábla régi `sonar-gate` cellája → `plugin: sonar`; az új
      `## Kódelemzés` szakasz — `Kódelemző:` a Sonar sorának neve, ha a `Sonar mode in cycle` és a
      `Sonar mode in CI` közül bármelyik nem `none` / `n/a` (az `undecided` is ide tartozik),
      különben `none — <a régi indok>` (a `## Sonar` szakasz mindkét esetben marad); a jelölő `6`.
      Az `--apply` a jóváhagyás után írja (a `--analyzer` a mező jóváhagyott értéke, ha a
      felhasználó mást mondott); a jelölőt csak `5`-ös fájlon emeli (a régebbi formátum többi
      tételét a `frissítés` maga vezeti át).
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
  notification-channel, issue-target, deploy-state, trial-deploy-state, trial-deploy-mode,
  dev-deploy-validate, dev-deploy-route, https-everywhere. A `values` a
  `## Telepítést érintő változások` feltétel-táblájának sorait is méri (üres sor, ismeretlen fajta
  vagy `config` érték), és az opcionális `## Tesztelési segédkód` tábláját (üres `Glob` cella, abszolút
  út, `..`-t tartalmazó minta, ismétlődő sor; a hiányzó szakasz nem hiba). A bekötött pluginok mezőit (a Sonarét is) a plugin `check` hookja méri
  (`static-checks.py --check`).

A `--conventions` alapja: a git gyökér `conventions.md`-je, git nélkül a munkakönyvtáré.
"""
import argparse
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from lang_keys import commands, fld, sec, ui  # noqa: E402
from doc_parsers import (BOUND_FIELDS, CONVENTIONS_FORMAT, bound_error_line, bound_field_errors,  # noqa: E402
                         bound_field_value, format_marker, section_body, support_code_errors)
import plugin_loader as pl  # noqa: E402

_HERE = Path(__file__).resolve().parent


def _static_checks():
    """A `static-checks.py` modulként (a táblát ugyanaz a parser olvassa, mint a futtatót)."""
    spec = importlib.util.spec_from_file_location("_static_checks", _HERE / "static-checks.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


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


# ── a `## Kódelemzés` szakasz ─────────────────────────────────────────────────
_FIELD_LINE = r"^\s*[-*]?\s*\*\*{name}:\*\*[ \t]*(?P<val>.*)$"


def analyzer_field(text):
    """(sorszám, nyers érték) a `## Kódelemzés` szakasz `Kódelemző` mezőjéből; (None, None), ha a
    szakasz hiányzik; (sor, "") — a szakasz megvan, a mező nincs vagy üres."""
    title, name = sec("cv_code_analysis"), fld("f_code_analyzer")
    lines = (text or "").splitlines()
    start = None
    for i, line in enumerate(lines):
        if re.match(r"^##\s+" + re.escape(title) + r"\s*$", line, re.IGNORECASE):
            start = i
            break
    if start is None:
        return None, None
    rx = re.compile(_FIELD_LINE.format(name=re.escape(name)), re.IGNORECASE)
    for i in range(start + 1, len(lines)):
        if re.match(r"^##\s", lines[i]):
            break
        m = rx.match(lines[i])
        if m:
            return i + 1, m.group("val").strip()
    return start + 1, ""


def _none_reason(value):
    """A `none — <indok>` indoka (üres, ha nincs); None, ha az érték nem `none`."""
    word = value.replace("`", "").strip()
    if not re.match(r"^none\b", word, re.IGNORECASE):
        return None
    return re.sub(r"^[\s`*_—–:-]+", "", word[4:]).strip()


def analyzer_errors(path):
    """A `Kódelemző` mező hibái (a `values` tételeinek alakjában, `message`-dzsel)."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except (OSError, TypeError):
        return []
    title, name = sec("cv_code_analysis"), fld("f_code_analyzer")
    cmd = commands("/as-project-setup code-analysis")

    def err(line, found, msg):
        return {"key": "code-analyzer", "field": name, "section": title, "line": line, "found": found,
                "allowed": [], "suggestion": None, "command": cmd, "message": msg}

    line, value = analyzer_field(text)
    if line is None:
        return [err(0, "", ui("cc_an_no_section", v1=title, v2=name, cmd=cmd))]
    if not value.replace("`", "").strip():
        return [err(line, "", ui("cc_an_empty", v1=name, v2=title, cmd=cmd))]
    word = value.replace("`", "").strip()
    if re.match(r"^undecided\b", word, re.IGNORECASE):
        return [err(line, word, ui("cc_an_undecided", v1=name, cmd=cmd))]
    reason = _none_reason(value)
    if reason is not None:
        return [] if len(reason) >= 8 else [err(line, word, ui("cc_an_none_reason", v1=name, cmd=cmd))]
    names = [n.strip(" `*") for n in word.split(",") if n.strip(" `*")]
    rows = _static_checks().parse_checks(text)
    if rows is None:
        return [err(line, word, ui("cc_an_no_table", v1=name, v2=sec("cv_static_checks"), cmd=cmd))]
    by_name = {r["name"].lower(): r for r in rows}
    out = []
    root = Path(path).resolve().parent
    for n in names:
        row = by_name.get(n.lower())
        if not row:
            out.append(err(line, word, ui("cc_an_no_row", v1=name, row=n, v2=sec("cv_static_checks"),
                                          rows=", ".join(f"`{r['name']}`" for r in rows) or "—", cmd=cmd)))
        elif "validate" not in (row["phases"] or []):
            out.append(err(line, word, ui("cc_an_phase", v1=name, row=n, cmd=cmd)))
        elif row["plugin"]:
            try:
                plugin = pl.load(row["plugin"], root)
            except pl.PluginError as e:
                out.append(err(line, word, ui("cc_an_plugin", v1=name, row=n, err=e, cmd=cmd)))
                continue
            if not plugin.analyzer:
                out.append(err(line, word, ui("cc_an_not_analyzer", v1=name, row=n, plugin=plugin.name, cmd=cmd)))
        elif not pl.sarif_rule(row["failure"]):
            out.append(err(line, word, ui("cc_an_exit_code", v1=name, row=n, cmd=cmd)))
    return out


def cmd_values(args):
    path = conventions_path(args.conventions)
    errors = bound_field_errors(path)
    if errors is not None:
        errors = errors + analyzer_errors(path) + support_code_errors(Path(path).read_text(encoding="utf-8"))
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


# ── a `6`-os formátum tételei (`upgrade`) ───────────────────────────────────────
def _sonar_word(block, field_key):
    """(szó, farok) egy Sonar-mezőből; ("", "") ha a mező nincs."""
    m = re.search(r"\*\*" + re.escape(fld(field_key)) + r":\*\*[ \t]*`?([^\s`]*)`?(.*)$", block or "",
                  re.MULTILINE)
    if not m:
        return "", ""
    return m.group(1).strip().lower(), re.sub(r"^[\s`*_—–-]+", "", m.group(2) or "").strip()


def upgrade_items(text):
    """A `6`-os formátum tételei: {"items": […], "analyzer": a javasolt érték, "insert_after": a
    statikus szakasz címe}."""
    sc = _static_checks()
    rows = sc.parse_checks(text) or []
    items = []
    lines = text.splitlines()
    static_title = sec("cv_static_checks")
    for row in rows:
        if not row.get("legacy_sonar"):
            continue
        n = next((i + 1 for i, ln in enumerate(lines) if ln.strip().startswith("|")
                  and re.search(r"(?<![\w-])" + re.escape(row["name"]) + r"(?![\w-])", ln)
                  and "sonar-gate" in ln.lower()), 0)
        items.append({"what": "cell", "row": row["name"], "line": n, "found": row["failure"],
                      "new": "`plugin: sonar`"})
    analyzer = None
    line, value = analyzer_field(text)
    if line is None:
        block = section_body(text, sec("cv_sonar"))
        cycle, cycle_tail = _sonar_word(block, "f_sonar_mode")
        ci, _ = _sonar_word(block, "f_sonar_in_ci")
        sonar_rows = [r["name"] for r in rows if r.get("plugin") == "sonar"]
        if block.strip() and not (cycle in ("none", "") and ci in ("none", "n/a", "")):
            analyzer = f"`{sonar_rows[0] if sonar_rows else 'sonar'}`"
        elif block.strip() and cycle == "none":
            analyzer = "none — " + (cycle_tail or ui("cc_up_reason_missing"))
        else:
            analyzer = None
        items.append({"what": "section", "section": sec("cv_code_analysis"), "field": fld("f_code_analyzer"),
                      "new": analyzer, "after": static_title})
    marker = format_marker(text)
    if marker is None or marker < CONVENTIONS_FORMAT:
        items.append({"what": "marker", "found": marker, "new": CONVENTIONS_FORMAT})
    return {"items": items, "analyzer": analyzer, "format": marker}


def apply_upgrade(text, plan, analyzer_override=None):
    """A tételek a szövegen; a jelölő csak az előző formátumról (`CONVENTIONS_FORMAT - 1`)."""
    cells = {it["line"] for it in plan["items"] if it["what"] == "cell"}
    lines = text.splitlines(keepends=True)
    for i in sorted(cells):
        if not i:
            continue
        raw = lines[i - 1]
        body = raw.rstrip("\r\n")
        nl = raw[len(body):]
        parts = re.split(r"(?<!\\)\|", body)
        # | név | parancs | bukás | fázis |  →  ["", " név ", " parancs ", " bukás ", " fázis ", ""]
        if len(parts) >= 4 and "sonar-gate" in parts[3].lower():
            parts[3] = " `plugin: sonar` "
            lines[i - 1] = "|".join(parts) + nl
    out = "".join(lines)
    for it in plan["items"]:
        if it["what"] != "section":
            continue
        value = analyzer_override or it["new"] or "none — <indok>"
        body = (f"## {it['section']}\n\n_{ui('cc_up_section_note')}_\n\n"
                f"- **{it['field']}:** {value}\n\n")
        m = re.search(r"^##\s+" + re.escape(it["after"]) + r"\s*$", out, re.MULTILINE | re.IGNORECASE)
        if m:
            nxt = re.search(r"^##\s", out[m.end():], re.MULTILINE)
            pos = m.end() + nxt.start() if nxt else len(out)
            out = out[:pos].rstrip("\n") + "\n\n" + body + out[pos:]
        else:
            out = out.rstrip("\n") + "\n\n" + body
    if plan["format"] == CONVENTIONS_FORMAT - 1:
        out = re.sub(r"(\*\*" + re.escape(fld("f_conventions_format")) + r":\*\*[ \t]*`?)\d+",
                     lambda m: m.group(1) + str(CONVENTIONS_FORMAT), out, count=1)
    return out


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
    path.write_text(apply_upgrade(text, plan, args.analyzer), encoding="utf-8")
    for it in plan["items"]:
        print("  ✓ " + _upgrade_line(it, args.analyzer))
    if plan["format"] not in (None, CONVENTIONS_FORMAT - 1) and plan["format"] < CONVENTIONS_FORMAT:
        print(ui("cc_up_older", v=plan["format"]))
    return 0


def _upgrade_line(it, override=None):
    if it["what"] == "cell":
        return ui("cc_up_cell", row=it["row"], found=it["found"])
    if it["what"] == "section":
        return ui("cc_up_section", v1=it["section"], v2=it["field"], value=override or it["new"] or "none — <indok>")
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
    u.add_argument("--analyzer", default=None, help=ui("cc_h_analyzer"))
    args = ap.parse_args()
    return {"values": cmd_values, "get": cmd_get, "upgrade": cmd_upgrade}[args.mode](args)


if __name__ == "__main__":
    sys.exit(main())
