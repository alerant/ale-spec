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
      A `8`-as formátum tételei: a `Tesztfájl-helyek` tábla új `Prefix` oszlopa — kategóriánként a
      javasolt prefix (a teszt-leltár azonosítójának kategória-része, `TI-<PREFIX>-NNNN`; a felhasználó
      jóváhagyja, egy eltérő választást a jóváhagyás után a cellában írsz át) —, és ha a régi,
      egyfájlos `docs-generated/test-description.md` megvan, az átalakítása (`test-inventory-check.py
      --migrate`, az `--apply` után).
      A `7`-es formátum tételei egy régebbi `conventions.md`-ben (a `/as-project-setup frissítés`
      táblájához): a `## Statikus és biztonsági ellenőrzések` tábla minden sora egy gyári `command`
      plugin-példány lesz az `implement_check` ponton (`.alespec-plugins/instance/<NN>-<név>/config.json`: a
      sor neve, a parancsa szó szerint — a `{round}` helyőrző `{out_dir}`-re írva —, a `priority` a
      sorok sorrendjében), a szakasz törlődik (a kimondottan üres táblánál csak ez), és a jelölő
      a mai formátumra emelkedik. Egy `plugin:` sor nem példány (a régi plugin-modell maradéka): a sor
      kimarad, és egy figyelmeztető sor mondja ki. A régi plugin-tartalmat (a `Kódelemzés` és a
      Sonar-szakasz) nem vezeti át. Az `--apply` a jóváhagyás után írja; a jelölőt csak `6`-os vagy `7`-es
      fájlon emeli (a régebbi formátum többi tételét a `frissítés` maga vezeti át); a létrehozott
      példányok `check`-jét a `frissítés` futtatja (`plugin-run.py --check <példány>`).
        0 = nincs tétel (a fájl már `7`-es), vagy az `--apply` lefutott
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
from lang_keys import fld, sec, ui  # noqa: E402
from doc_parsers import (BOUND_FIELDS, CONVENTIONS_FORMAT, bound_error_line, bound_field_errors,  # noqa: E402
                         bound_field_value, format_marker, support_code_errors)
from lang_keys import lang as keys_lang  # noqa: E402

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


# ── a `7`-es formátum tételei (`upgrade`) ───────────────────────────────────────
SEP_RE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
EMPTY = {"", "-", "–", "—", "n/a", "nincs", "none"}
PLUGINS_DIR = ".alespec-plugins"
INSTANCE_RE = re.compile(r"^(\d{2})-[a-z][a-z0-9-]*$")
INSTANCE_MAX = 40


def static_section(text):
    """(kezdet, vég, sorok) — a régi `## Statikus és biztonsági ellenőrzések` szakasz helye a
    szövegben és a táblájának sorai ({name, command, plugin}); None, ha nincs szakasz."""
    title = sec("cv_static_checks")
    m = re.search(r"^##[ \t]+" + re.escape(title) + r"[ \t]*\n", text, re.MULTILINE | re.IGNORECASE)
    if not m:
        return None
    nxt = re.search(r"^##\s", text[m.end():], re.MULTILINE)
    end = m.end() + nxt.start() if nxt else len(text)
    rows, in_table = [], False
    for line in text[m.end():end].splitlines():
        if SEP_RE.match(line):
            in_table = True
            continue
        if not in_table or not line.strip().startswith("|"):
            continue
        cells = [c.replace("\\|", "|").strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        cells += [""] * (3 - len(cells))
        name, command, failure = cells[0].strip("`* "), cells[1].strip(), cells[2]
        if command.startswith("`") and command.endswith("`"):
            command = command[1:-1].strip()
        if name.lower() in EMPTY or command.lower() in EMPTY:
            continue
        rows.append({"name": name, "command": command,
                     "plugin": bool(re.match(r"^\s*`?\s*plugin:", failure or "", re.IGNORECASE))})
    return m.start(), end, rows


def instance_slug(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.strip().lower()).strip("-") or "check"
    if not s[0].isalpha():
        s = "check-" + s
    return s[:INSTANCE_MAX - 3].rstrip("-")


LEGACY_INVENTORY = "docs-generated/test-description.md"
MANUAL_WORDS = ("manual", "kézi", "kezi")


def suggest_prefixes(cats):
    """{kategória: javasolt prefix}: egyszavas név → a kezdőbetű (`unit` → `U`), többszavas → a név
    nagybetűvel (`e2e-dev` → `E2E-DEV`); ütközésnél a teljes név, aztán számozva. A minta nélküli
    kategória csak akkor kap, ha kézi (`manual` → `M`)."""
    out, used = {}, set()
    for cat, globs in cats:
        if not globs and not any(w in cat.lower() for w in MANUAL_WORDS):
            out[cat] = ""
            continue
        words = [w for w in re.split(r"[-_\s]+", cat) if w]
        cands = ([words[0][0].upper()] if len(words) == 1 and words[0][0].isalpha() else []) \
            + ["-".join(w.upper() for w in words)]
        pick = next((c for c in cands if c and c[0].isalpha() and c not in used), None)
        if pick is None:
            base = cands[-1] if cands[-1][:1].isalpha() else "T" + cands[-1]
            k = 2
            while f"{base}{k}" in used:
                k += 1
            pick = f"{base}{k}"
        used.add(pick)
        out[cat] = pick
    return out


def locations_table(text):
    """A `### Tesztfájl-helyek` tábla: (fejléc sor-index, [(sor-index, kategória, globok)], van-e Prefix
    oszlop) a sorokra bontott szövegben, vagy None."""
    from doc_parsers import MD_ROW_RE, MD_SEPARATOR_RE, section_body, split_cells
    lines = text.split("\n")
    body = section_body(text, sec("cv_test_execution"))
    if not body:
        return None
    start = text.find(body)
    first = text[:start].count("\n")
    head, rows, has_prefix = None, [], False
    for i in range(first, first + body.count("\n") + 1):
        if i >= len(lines):
            break
        m = MD_ROW_RE.match(lines[i])
        if not m:
            if head is not None and rows:
                break
            continue
        if MD_SEPARATOR_RE.match(lines[i]):
            continue
        cells = [c.strip().strip("`").strip() for c in split_cells(m.group(1))]
        low = [c.lower() for c in cells]
        if head is None:
            if "glob" in low:
                head, has_prefix = i, "prefix" in low
            continue
        glob = cells[low.index("glob") if "glob" in low else 1] if len(cells) > 1 else ""
        rows.append((i, cells[0], [] if glob in ("", "—", "-") else [glob]))
    return (head, rows, has_prefix) if head is not None else None


def _table_header_line(lines, start, end, first_words):
    """Az első olyan táblafej sorindexe [start, end) között, amelyet elválasztó sor követ, és amelynek első
    cellája a `first_words` egyike; vagy None."""
    for i in range(start, min(end, len(lines) - 1)):
        s = lines[i].strip()
        if s.startswith("|") and SEP_RE.match(lines[i + 1]):
            first = s.strip("|").split("|")[0].strip().strip("`*").lower()
            if first in first_words:
                return i
    return None


def _section_range(lines, title):
    for i, line in enumerate(lines):
        if re.match(r"^##[ \t]+" + re.escape(title) + r"[ \t]*$", line.strip(), re.IGNORECASE):
            j = next((k for k in range(i + 1, len(lines)) if lines[k].startswith("## ")), len(lines))
            return i + 1, j
    return None


WORKDIR_TABLES = (("cv_test_execution", ("kategória", "kategoria", "category")),
                  ("cv_test_reporting", ("teszt-kategória", "test category")))


def workdir_targets(text):
    """A `9`-es formátum tábláinak fejléc-indexei, amelyekből hiányzik a `Munkakönyvtár` oszlop."""
    from doc_parsers import WORKDIR_HEADER_WORDS
    lines = text.split("\n")
    out = []
    for key, words in WORKDIR_TABLES:
        rng = _section_range(lines, sec(key))
        if not rng:
            continue
        i = rng[0]
        while True:
            h = _table_header_line(lines, i, rng[1], words)
            if h is None:
                break
            cells = [c.strip().lower() for c in lines[h].strip().strip("|").split("|")]
            if not any(c in WORKDIR_HEADER_WORDS for c in cells) and "glob" not in cells:
                out.append((key, h))
            i = h + 2
    return out


def version_field(text):
    """A régi `**Verzió-szinkron parancs:** <érték>` sor (sorindex, érték), vagy None."""
    lines = text.split("\n")
    rng = _section_range(lines, sec("cv_versioning"))
    if not rng:
        return None
    rx = re.compile(r"^\s*-?\s*\*\*" + re.escape(fld("f_version_sync_command")) + r":\*\*[ \t]*(.*?)\s*$")
    for i in range(*rng):
        m = rx.match(lines[i])
        if m:
            return i, re.sub(r"\s*_\(.*\)_\s*$", "", m.group(1)).strip() or "—"
    return None


def _yes_no(yes):
    hu = keys_lang() == "hu"
    return ("igen" if hu else "yes") if yes else ("nem" if hu else "no")


def deploy_lines(text):
    """A `10`-es formátum tételei: a deploy- és a próba-állapot `undecided`
    értéke → `not-needed — <indok>`; a hiányzó `Ciklusvégi dev-teszt` mező. [(tétel, sorindex)]."""
    lines = text.split("\n")
    rng = _section_range(lines, sec("cv_deploy"))
    if not rng:
        return []
    out, state_line, has_cdt = [], None, False
    pr = re.search(r"^\s*[-*]?\s*\*\*PR submission:\*\*[ \t]*`?yes", text, re.MULTILINE | re.IGNORECASE)
    for i in range(*rng):
        for key, reason in (("f_deploy_state", "rs_deploy_pr" if pr else "rs_deploy_local"),
                            ("f_trial_deploy_status", "rs_trial_none")):
            m = re.match(r"^\s*[-*]?\s*\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*`?undecided\b", lines[i])
            if m:
                out.append(({"what": "deploy_undecided", "field": fld(key),
                             "value": f"not-needed — {ui(reason)}"}, i))
            if key == "f_deploy_state" and re.match(r"^\s*[-*]?\s*\*\*" + re.escape(fld(key)) + r":\*\*", lines[i]):
                state_line = i
        if re.match(r"^\s*[-*]?\s*\*\*" + re.escape(fld("f_cycle_dev_test")) + r":\*\*", lines[i]):
            has_cdt = True
    if not has_cdt and state_line is not None:
        out.append(({"what": "cycle_dev_test", "field": fld("f_cycle_dev_test"), "value": _yes_no(False),
                     "section": sec("cv_deploy")}, state_line))
    return out


def upgrade_items(text, plugins_dir=None):
    """A `7`-es és a `8`-as formátum tételei: a statikus tábla sorai (példány), a szakasz törlése; a
    `Tesztfájl-helyek` tábla `Prefix` oszlopa (kategóriánként a javasolt prefix — a teszt-leltár
    azonosítójának kategória-része, a felhasználó jóváhagyásával), a régi egyfájlos teszt-leltár
    átalakítása; a jelölő. {"items": […], "format": a mostani jelölő, "section": (kezdet, vég) | None,
    "prefixes": {kategória: prefix}}."""
    items = []
    prefixes = {}
    marker = format_marker(text)
    found = static_section(text)
    if found:
        used = set()
        if plugins_dir and Path(plugins_dir).is_dir():
            for d in Path(plugins_dir).iterdir():
                mm = INSTANCE_RE.match(d.name)
                if mm and d.is_dir():
                    used.add(int(mm.group(1)))
        nn = max(used, default=0)
        prio = 0
        for row in found[2]:
            if row["plugin"]:
                items.append({"what": "plugin_row", "name": row["name"]})
                continue
            nn += 1
            prio += 10
            items.append({"what": "instance", "name": row["name"],
                          "instance": f"{nn:02d}-{instance_slug(row['name'])}",
                          "command": row["command"].replace("{round}", "{out_dir}"), "priority": prio})
        items.append({"what": "section", "title": sec("cv_static_checks")})
    table = locations_table(text)
    if table and not table[2]:
        prefixes = suggest_prefixes([(c, g) for _i, c, g in table[1]])
        for cat, pre in prefixes.items():
            items.append({"what": "prefix", "category": cat, "new": pre or "—"})
    # the instance folder is `<root>/.alespec-plugins/instance/`: the project root is two levels up
    if plugins_dir and (Path(plugins_dir).parent.parent / LEGACY_INVENTORY).is_file():
        items.append({"what": "migrate", "path": LEGACY_INVENTORY})
    for key, _h in workdir_targets(text):
        items.append({"what": "workdir", "table": sec(key)})
    vf = version_field(text)
    if vf:
        items.append({"what": "version_table", "value": vf[1]})
    items.extend(it for it, _i in deploy_lines(text))
    if marker is None or marker < CONVENTIONS_FORMAT:
        items.append({"what": "marker", "found": marker, "new": CONVENTIONS_FORMAT})
    return {"items": items, "format": marker, "section": found[:2] if found else None, "prefixes": prefixes}


def apply_upgrade(text, plan, root):
    """A példányok kiírása, a szakasz törlése, a jelölő (csak az előző formátumról)."""
    for it in plan["items"]:
        if it["what"] != "instance":
            continue
        import plugin_loader as pl
        d = pl.instances_dir(root) / it["instance"]
        d.mkdir(parents=True, exist_ok=True)
        cfg = {"plugin": "command", "enabled": True,
               "run": [{"point": "implement_check", "priority": it["priority"]}], "teardown": [],
               "plugin_settings": {"cmd": it["command"]}}
        (d / "config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if plan.get("prefixes"):
        table = locations_table(text)
        if table and not table[2]:
            lines = text.split("\n")
            head = table[0]
            lines[head] = lines[head].rstrip().rstrip("|").rstrip() + " | Prefix |"
            if head + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[head + 1]):
                lines[head + 1] = lines[head + 1].rstrip() + "---|"
            for i, cat, _g in table[1]:
                pre = plan["prefixes"].get(cat) or ""
                lines[i] = lines[i].rstrip().rstrip("|").rstrip() + (f" | `{pre}` |" if pre else " | — |")
            text = "\n".join(lines)
    if plan["section"]:
        start, end = plan["section"]
        text = text[:start] + text[end:].lstrip("\n")
    if any(it["what"] == "workdir" for it in plan["items"]):
        lines = text.split("\n")
        for _key, h in workdir_targets(text):
            lines[h] = lines[h].rstrip().rstrip("|").rstrip() + f" | {fld('f_workdir')} |"
            lines[h + 1] = lines[h + 1].rstrip() + "---|"
            k = h + 2
            while k < len(lines) and lines[k].strip().startswith("|"):
                lines[k] = lines[k].rstrip().rstrip("|").rstrip() + " | — |"
                k += 1
        text = "\n".join(lines)
    vf = version_field(text)
    if vf and any(it["what"] == "version_table" for it in plan["items"]):
        lines = text.split("\n")
        value = vf[1]
        cell = value if value.startswith("`") or value.lower() in EMPTY or value.lower() == "undecided" \
            else f"`{value.strip('`')}`"
        lines[vf[0]:vf[0] + 1] = [f"| {fld('f_vs_module')} | {fld('f_workdir')} | {fld('f_version_sync_command')} |",
                                  "|---|---|---|", f"| — | — | {cell} |"]
        text = "\n".join(lines)
    found = deploy_lines(text)
    if found:
        lines = text.split("\n")
        for it, i in sorted(found, key=lambda x: -x[1]):
            if it["what"] == "deploy_undecided":
                lines[i] = f"**{it['field']}:** `{it['value']}`"
            else:
                k = i + 1
                lines.insert(k, f"**{it['field']}:** {it['value']}")
        text = "\n".join(lines)
    if plan["format"] is not None and plan["format"] >= CONVENTIONS_FORMAT - 3:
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
    root = path.resolve().parent
    import plugin_loader as pl
    plan = upgrade_items(text, pl.instances_dir(root))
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
    path.write_text(apply_upgrade(text, plan, root), encoding="utf-8")
    for it in plan["items"]:
        print(("  ⚠ " if it["what"] == "plugin_row" else "  ✓ ") + _upgrade_line(it))
    made = [it["instance"] for it in plan["items"] if it["what"] == "instance"]
    if made:
        print(ui("cc_up_check", cmds="\n".join(f"  plugin-run.py --check {n}" for n in made)))
    if any(it["what"] == "migrate" for it in plan["items"]):
        print(ui("cc_up_migrate_next", path=LEGACY_INVENTORY))
    if plan["format"] is not None and plan["format"] < CONVENTIONS_FORMAT - 3:
        print(ui("cc_up_older", v=plan["format"]))
    return 0


def _upgrade_line(it):
    if it["what"] == "instance":
        return ui("cc_up_instance", name=it["name"], instance=it["instance"], cmd=it["command"])
    if it["what"] == "plugin_row":
        return ui("cc_up_plugin_row", name=it["name"])
    if it["what"] == "section":
        return ui("cc_up_section", title=it["title"])
    if it["what"] == "prefix":
        return ui("cc_up_prefix", category=it["category"], prefix=it["new"])
    if it["what"] == "migrate":
        return ui("cc_up_migrate", path=it["path"])
    if it["what"] == "workdir":
        return ui("cc_up_workdir", table=it["table"], col=fld("f_workdir"))
    if it["what"] == "version_table":
        return ui("cc_up_version_table", field=fld("f_version_sync_command"), value=it["value"])
    if it["what"] == "deploy_undecided":
        return ui("cc_up_deploy_undecided", field=it["field"], value=it["value"])
    if it["what"] == "cycle_dev_test":
        return ui("cc_up_cycle_dev_test", section=it["section"], field=it["field"], value=it["value"])
    return ui("cc_up_marker", found=it["found"] if it["found"] is not None else "—", new=it["new"])


def planned_rows(text):
    """A `planned — <parancs>` sorok: [(hely, kategória / modul, a tervezett parancs)] — a futtatási tábla, a
    riport-tábla és a verzió-szinkron táblája."""
    from doc_parsers import parse_matrix, planned_command, section_body, split_cells, MD_ROW_RE, MD_SEPARATOR_RE
    out = []
    for row in parse_matrix(text, sec("cv_test_execution")):
        if row.get("planned") is not None:
            out.append((sec("cv_test_execution"), row["kategoria"], row["planned"]))
    for key, cmd_idx in (("cv_test_reporting", 3), ("cv_versioning", 2)):
        for line in section_body(text, sec(key)).splitlines():
            m = MD_ROW_RE.match(line)
            if not m or MD_SEPARATOR_RE.match(line):
                continue
            cells = [c.strip() for c in split_cells(m.group(1))]
            if len(cells) > cmd_idx and planned_command(cells[cmd_idx]) is not None:
                out.append((sec(key), cells[0], planned_command(cells[cmd_idx])))
    return out


def cmd_planned(args):
    path = conventions_path(args.conventions)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        print(ui("cc_no_conventions", path=path), file=sys.stderr)
        return 2
    rows = planned_rows(text)
    if args.json:
        print(json.dumps([{"section": s, "row": r, "planned": c} for s, r, c in rows], ensure_ascii=False, indent=2))
        return 0
    if not rows:
        print(ui("cc_planned_none"))
        return 0
    print(ui("cc_planned_head", n=len(rows), field=fld("f_builds_build")))
    for s_, r, c in rows:
        print(f"  - {s_} · {r}: {c or '—'}")
    return 0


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
    pl = sub.add_parser("planned", help=ui("cc_h_planned"))
    pl.add_argument("--conventions", help=ui("cc_h_conventions"))
    pl.add_argument("--json", action="store_true", help=ui("cc_h_json"))
    args = ap.parse_args()
    return {"values": cmd_values, "get": cmd_get, "upgrade": cmd_upgrade, "planned": cmd_planned}[args.mode](args)


if __name__ == "__main__":
    sys.exit(main())
