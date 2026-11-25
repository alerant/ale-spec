#!/usr/bin/env python3
"""A keret pluginjainak betöltője — egy olvasó minden fogyasztónak (a `static-checks.py`, a
`conventions-check.py`, a `00` és a CI-belépő is ezt hívja, hogy ne térhessenek el).

Egy plugin egy mappa: `plugins/<fajta>/<név>/`, benne a `plugin.json`, a hookok (`hooks/`) és a
nyelvi szövegek (`lang/<nyelv>/`). A négy fajta (`command` — külső eszköz egy ponton,
életciklussal; `agent`, `skill`, `tool`) a sémában létezik; ebben a keret-verzióban csak a
`command` töltődik be, a többi érthető üzenettel `exit 2`.

Két hely, a név a kettő között egyedi (ütközés → `exit 2`, felülírás nincs):
  · a keret beépített pluginjai — telepítve a scriptek mellett (`<scripts>/plugins/`), a
    forrásfában a `prompts/plugins/` (a modul mappájához képest `plugins/`, ennek híján
    `../plugins/`);
  · a projekt saját pluginjai — `.alespec-plugins/<fajta>/<név>/` a repó gyökerében (követett,
    kézzel bemásolva).

A `plugin.json` (a `command` fajtához): `name` (= a mappa), `kind` (= a szülőmappa),
`version`, `description` (`{"hu": …, "en": …}`, legalább egy nyelv) kötelező; `phases`
(`implement`, `validate`; alap `["validate"]`), `analyzer` (kódelemző-e), `hooks`
(`check`, `setup`, `command`, `verdict`, `teardown`, `forget-cycle` → a plugin mappájához
képesti út, vagy a `verdict`-nél `builtin:exit-code` / `builtin:sarif`; hiányzó `verdict` =
`builtin:exit-code`), `sarif` (`{"file": …, "threshold": …}` a `builtin:sarif`-hez),
`items` (a tételek alapértéke: `fixer`, `blocking`), `settings`, `texts` választható.

A hookok: külön folyamat a repó gyökeréből (`python3 <hook>` a `.py`-ra, egyébként a
futtatható fájl), környezeti változókkal (`AS_PLUGIN_DIR`, `AS_PLUGIN_NAME`, `AS_ROUND_DIR`,
`AS_OUT_DIR`, `AS_CYCLE`, `AS_PHASE`, `AS_RUN` — `local` | `ci` —, `AS_CONVENTIONS`, `AS_ROW`,
`AS_LANG`, `AS_SCRIPTS_DIR`; a `verdict`-nek `AS_EXIT` és `AS_LOG` is). Kilépő kód minden
hooknál: `0` rendben · `2` konfigurációs hiba (STOP) · `4` környezeti hiba · `10` nem fut
(SKIPPED).

A `result.json` (`<kör-mappa>/plugins/<sor>/result.json`): `plugin`, `verdict` (`PASS` ·
`FAIL` · `ENV` · `STOP` · `SKIPPED`), `reason` (a nem-PASS ítéletnél kötelező), `items[]`
(`id` — stabil, a leállási számláló erre egyezik —, `title`, `blocking`, `fixer`;
választható `severity`, `location`, `evidence` — a kör mappáján belül —, `threshold`),
`artifacts[]`. `FAIL` blokkoló tétel nélkül érvénytelen.

CLI:
    plugin_loader.py list [--json]              # a látható pluginok: név, fajta, hely
    plugin_loader.py show <név> [--json]        # egy plugin ellenőrzött leírása; hibánál exit 2
    plugin_loader.py text <név> <szöveg>        # a plugin nyelvi szövegének útja (pl.
                                                # `setup_interview`) a projekt nyelvén
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

from lang_keys import lang, ui

KINDS = ("command", "agent", "skill", "tool")
SUPPORTED = ("command",)
HOOKS = ("check", "setup", "command", "verdict", "teardown", "forget-cycle")
BUILTIN_VERDICTS = ("builtin:exit-code", "builtin:sarif")
PHASES = ("implement", "validate")
VERDICTS = ("PASS", "FAIL", "ENV", "STOP", "SKIPPED")
FIXERS = ("as-implement-fixer", "as-review-fixer", "none")
REQUIRED = ("name", "kind", "version", "description")
NAME_RE = re.compile(r"^[a-z0-9-]+$")
PROJECT_DIR = ".alespec-plugins"
# a hookok kilépő kódjai
OK, CONFIG, ENV, SKIP = 0, 2, 4, 10
SEVERITIES = ("info", "low", "medium", "high", "critical")

_HERE = Path(__file__).resolve().parent


class PluginError(Exception):
    """Konfigurációs hiba a plugin betöltésekor (a hívó `exit 2`-vel áll meg)."""


# ── a helyek ────────────────────────────────────────────────────────────────────

def builtin_root():
    """A keret beépített pluginjainak gyökere: telepítve a scriptek mellett, a forrásfában
    a `prompts/plugins/`; None, ha egyik sincs."""
    for d in (_HERE / "plugins", _HERE.parent / "plugins"):
        if d.is_dir():
            return d
    return None


def project_root(conventions="conventions.md"):
    """A repó gyökere: a `conventions.md` mappája."""
    return Path(conventions).resolve().parent


def _places(root):
    out = []
    b = builtin_root()
    if b:
        out.append(("builtin", b))
    out.append(("project", Path(root) / PROJECT_DIR))
    return out


def _candidates(name, root):
    """[(hely, fajta-mappa neve, mappa)] — minden olyan mappa, amelynek a neve `name`."""
    out = []
    for source, base in _places(root):
        if not base.is_dir():
            continue
        for kind_dir in sorted(p for p in base.iterdir() if p.is_dir()):
            d = kind_dir / name
            if d.is_dir():
                out.append((source, kind_dir.name, d))
    return out


def discover(root):
    """{név: [(hely, fajta, mappa)]} — minden látható plugin-mappa, ellenőrzés nélkül."""
    found = {}
    for source, base in _places(root):
        if not base.is_dir():
            continue
        for kind_dir in sorted(p for p in base.iterdir() if p.is_dir()):
            for d in sorted(p for p in kind_dir.iterdir() if p.is_dir()):
                found.setdefault(d.name, []).append((source, kind_dir.name, d))
    return found


# ── a `plugin.json` ellenőrzése ─────────────────────────────────────────────────

class Plugin:
    def __init__(self, name, kind, directory, source, manifest):
        self.name, self.kind, self.dir, self.source, self.manifest = name, kind, directory, source, manifest
        self.phases = list(manifest.get("phases") or ["validate"])
        self.analyzer = bool(manifest.get("analyzer"))
        items = manifest.get("items") or {}
        self.item_defaults = {"fixer": items.get("fixer", "as-implement-fixer"),
                              "blocking": items.get("blocking", True)}
        self.settings = manifest.get("settings") or {}
        self.texts = manifest.get("texts") or {}
        self.sarif = manifest.get("sarif") or {}
        hooks = dict(manifest.get("hooks") or {})
        hooks.setdefault("verdict", "builtin:exit-code")
        self.hooks = hooks

    def hook_path(self, hook):
        value = self.hooks.get(hook)
        if not value or value.startswith("builtin:"):
            return None
        return self.dir / value

    def describe(self):
        return {"name": self.name, "kind": self.kind, "source": self.source, "dir": self.dir.as_posix(),
                "version": self.manifest.get("version"), "phases": self.phases, "analyzer": self.analyzer,
                "hooks": self.hooks, "items": self.item_defaults, "settings": self.settings,
                "texts": self.texts, "description": self.manifest.get("description")}


def _validate(name, kind, directory, source):
    path = directory / "plugin.json"
    if kind not in KINDS:
        raise PluginError(ui("pl_unknown_kind", kind=kind, path=directory.as_posix(), kinds=" · ".join(KINDS)))
    if not path.is_file():
        raise PluginError(ui("pl_no_manifest", path=path.as_posix()))
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise PluginError(ui("pl_bad_json", path=path.as_posix(), err=e))
    if not isinstance(manifest, dict):
        raise PluginError(ui("pl_bad_json", path=path.as_posix(), err="{…}"))
    for field in REQUIRED:
        if not manifest.get(field):
            raise PluginError(ui("pl_missing_field", field=field, path=path.as_posix()))
    if manifest["name"] != name:
        raise PluginError(ui("pl_name_mismatch", got=manifest["name"], want=name, path=path.as_posix()))
    if manifest["kind"] != kind:
        raise PluginError(ui("pl_kind_mismatch", got=manifest["kind"], want=kind, path=path.as_posix()))
    desc = manifest["description"]
    if not isinstance(desc, dict) or not any(isinstance(desc.get(k), str) and desc[k].strip()
                                             for k in ("hu", "en")):
        raise PluginError(ui("pl_bad_description", path=path.as_posix()))
    if kind not in SUPPORTED:
        raise PluginError(ui("pl_unsupported", kind=kind, name=name))
    for phase in manifest.get("phases") or []:
        if phase not in PHASES:
            raise PluginError(ui("pl_bad_phase", phase=phase, path=path.as_posix()))
    for hook, value in (manifest.get("hooks") or {}).items():
        if hook not in HOOKS:
            raise PluginError(ui("pl_bad_hook", hook=hook, hooks=", ".join(HOOKS), path=path.as_posix()))
        if not isinstance(value, str) or not value.strip():
            raise PluginError(ui("pl_hook_missing", hook=hook, file=str(value)))
        if value.startswith("builtin:"):
            if hook != "verdict" or value not in BUILTIN_VERDICTS:
                raise PluginError(ui("pl_bad_builtin", hook=hook, value=value))
            continue
        if not (directory / value).is_file():
            raise PluginError(ui("pl_hook_missing", hook=hook, file=(directory / value).as_posix()))
    if (manifest.get("hooks") or {}).get("verdict") == "builtin:sarif":
        sarif = manifest.get("sarif") or {}
        if not sarif.get("file") or str(sarif.get("threshold", "")).lower() not in SEVERITIES:
            raise PluginError(ui("pl_sarif_missing", path=path.as_posix()))
    fixer = (manifest.get("items") or {}).get("fixer")
    if fixer is not None and fixer not in FIXERS:
        raise PluginError(ui("pl_bad_fixer", fixer=fixer, where=path.as_posix()))
    return Plugin(name, kind, directory, source, manifest)


def load(name, root="."):
    """Az ellenőrzött plugin; hibánál `PluginError` (a hívó `exit 2`)."""
    if not NAME_RE.match(name or ""):
        raise PluginError(ui("pl_bad_name", name=name))
    found = _candidates(name, root)
    if not found:
        places = ", ".join(f"`{p.as_posix()}/<fajta>/{name}`" if src == "builtin" else
                           f"`{PROJECT_DIR}/<fajta>/{name}`" for src, p in _places(root))
        raise PluginError(ui("pl_not_found", name=name, places=places))
    if len(found) > 1:
        a, b = found[0][2], found[1][2]
        raise PluginError(ui("pl_conflict", name=name, a=a.as_posix(), b=b.as_posix()))
    source, kind, directory = found[0]
    return _validate(name, kind, directory, source)


# A prompt nyelvén települő szövegek (a javító ágens utasítása): a telepítésben a projekt
# nyelvétől eltérő nyelvi mappában is állhatnak — ez nem tartalék-eset.
PROMPT_LANG_TEXTS = ("fix_guide",)


def text_path(plugin, key, language=None):
    """A plugin egy nyelvi szövegének útja (`texts[key]`, a `{lang}` a projekt nyelve); ha a
    projekt nyelvén nincs, a plugin meglévő nyelvéből (második elem: igaz — a prompt nyelvén
    települő szövegnél nem). None, ha a plugin ilyen szöveget nem ad."""
    rel = plugin.texts.get(key)
    if not rel:
        return None, False
    language = language or lang() or "hu"
    p = plugin.dir / rel.replace("{lang}", language)
    if p.is_file():
        return p, False
    for other in sorted((plugin.dir / "lang").glob("*")) if (plugin.dir / "lang").is_dir() else []:
        q = plugin.dir / rel.replace("{lang}", other.name)
        if q.is_file():
            return q, key not in PROMPT_LANG_TEXTS
    return None, False


# ── a futás ─────────────────────────────────────────────────────────────────────

def run_kind(ci=False, local=False):
    """`ci` | `local` — a mai szabály: `ci`, ha `--ci`, `AS_CI_RUN=1` vagy `AS_SONAR_SCOPE=ci`;
    `local`, ha `--local`, `AS_SONAR_SCOPE=cycle` (a CI `--local` köre), vagy egyik sincs."""
    if local:
        return "local"
    scope = os.environ.get("AS_SONAR_SCOPE", "").strip().lower()
    if scope in ("ci", "cycle"):
        return "ci" if scope == "ci" else "local"
    return "ci" if ci or os.environ.get("AS_CI_RUN") == "1" else "local"


def hook_env(plugin, ctx):
    """A hook környezete: a futás env-je + az `AS_*` változók + a scriptek mappája a
    `PYTHONPATH` elején (a beépített plugin a keret moduljait importálhatja)."""
    env = dict(os.environ)
    base = {"AS_PLUGIN_DIR": plugin.dir.as_posix(), "AS_PLUGIN_NAME": plugin.name,
            "AS_ROUND_DIR": "", "AS_OUT_DIR": "", "AS_CYCLE": "", "AS_PHASE": "", "AS_RUN": "local",
            "AS_CONVENTIONS": "conventions.md", "AS_ROW": plugin.name, "AS_LANG": lang() or "",
            "AS_SCRIPTS_DIR": _HERE.as_posix()}
    base.update({k: ("" if v is None else str(v)) for k, v in (ctx or {}).items()})
    env.update(base)
    env["PYTHONPATH"] = _HERE.as_posix() + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    return env


def run_hook(plugin, hook, ctx, cwd, args=(), stdin=None, timeout=1800):
    """(kód, stdout, stderr), vagy None, ha a pluginnek nincs ilyen hookja. A nem szerződés
    szerinti kód (pl. egy elszállt script `1`-e) környezeti hiba (`4`)."""
    path = plugin.hook_path(hook)
    if path is None:
        return None
    argv = ([sys.executable, str(path)] if path.suffix == ".py" else [str(path)]) + list(args)
    try:
        proc = subprocess.run(argv, cwd=cwd, env=hook_env(plugin, ctx), input=stdin, capture_output=True,
                              text=True, encoding="utf-8", errors="replace", timeout=timeout)
    except subprocess.TimeoutExpired:
        return ENV, "", ui("pl_hook_timeout", hook=hook, name=plugin.name, timeout=timeout)
    except OSError as e:
        return ENV, "", ui("pl_hook_failed", hook=hook, name=plugin.name, err=e)
    code = proc.returncode
    out, err = proc.stdout or "", proc.stderr or ""
    if code not in (OK, CONFIG, ENV, SKIP):
        err = (err + "\n" if err else "") + ui("pl_hook_bad_code", hook=hook, name=plugin.name, code=code)
        code = ENV
    return code, out, err


_CYCLE_RE = re.compile(r"cycle-0*(\d+(?:\.\d+)?)(?![\d.]\d)(_priority(?=_))?")


def cycle_token(*candidates):
    """`cycle-NN` az első olyan útvonalból/névből, amelyben van; különben None. Az előrevett
    ciklus (`cycle-13_priority_x`) `cycle-13-priority`: a futó ciklus régi számát veszi át, a
    saját adatai (pl. egy elemző kulcsa) nem lehetnek az övéi."""
    for c in candidates:
        if not c:
            continue
        m = _CYCLE_RE.search(str(c))
        if m:
            whole, _, sub = m.group(1).partition(".")
            return (f"cycle-{int(whole):02d}" + (f".{int(sub)}" if sub else "")
                    + ("-priority" if m.group(2) else ""))
    return None


def last_line(*texts):
    for text in texts:
        lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip()]
        if lines:
            return lines[-1]
    return ""


# ── a `result.json` ─────────────────────────────────────────────────────────────

VERDICT_OF_CODE = {CONFIG: "STOP", ENV: "ENV", SKIP: "SKIPPED"}


def make_result(plugin_name, verdict, reason=None, items=(), artifacts=(), row=None):
    out = {"plugin": plugin_name, "verdict": verdict}
    if row:
        out["row"] = row
    if reason:
        out["reason"] = reason
    out["items"] = list(items)
    out["artifacts"] = list(artifacts)
    return out


def write_result(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_result(path, name, defaults=None, round_dir=None):
    """(adat, hiba) — a `result.json` ellenőrizve; a tétel hiányzó `fixer` / `blocking`
    mezője a plugin alapértékéből. Hiba: a szöveg (a hívó `exit 2`)."""
    path = Path(path)
    if not path.is_file():
        return None, ui("pl_result_missing", name=name, path=path.as_posix())
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return None, ui("pl_result_bad", name=name, path=path.as_posix(), why=e)

    def bad(why):
        return None, ui("pl_result_bad", name=name, path=path.as_posix(), why=why)

    if not isinstance(data, dict):
        return bad("{…}")
    verdict = data.get("verdict")
    if verdict not in VERDICTS:
        return bad(ui("pl_why_verdict", v=verdict, all=" · ".join(VERDICTS)))
    if verdict != "PASS" and not str(data.get("reason") or "").strip():
        return bad(ui("pl_why_reason"))
    items = data.get("items") or []
    if not isinstance(items, list):
        return bad(ui("pl_why_items"))
    defaults = defaults or {"fixer": "as-implement-fixer", "blocking": True}
    for n, item in enumerate(items, 1):
        if not isinstance(item, dict):
            return bad(ui("pl_why_item", n=n, field="{…}"))
        item.setdefault("fixer", defaults["fixer"])
        item.setdefault("blocking", defaults["blocking"])
        for field in ("id", "title"):
            if not str(item.get(field) or "").strip():
                return bad(ui("pl_why_item", n=n, field=field))
        if item["fixer"] not in FIXERS:
            return bad(ui("pl_bad_fixer", fixer=item["fixer"], where=f"items[{n}]"))
        ev = item.get("evidence")
        if ev and round_dir and not _inside(ev, round_dir):
            return bad(ui("pl_why_evidence", path=ev))
    if verdict == "FAIL" and not any(i.get("blocking") for i in items):
        return bad(ui("pl_why_fail_nonblocking"))
    data["items"] = items
    data.setdefault("artifacts", [])
    return data, None


def _inside(path, folder):
    try:
        Path(path).resolve().relative_to(Path(folder).resolve())
        return True
    except ValueError:
        return False


# ── a beépített ítéletek ────────────────────────────────────────────────────────

def builtin_exit_code(row, code, log, defaults=None, plugin=None):
    """`builtin:exit-code` — a `0` PASS, minden más egy tétel: `static: <sor>`."""
    defaults = defaults or {"fixer": "as-implement-fixer", "blocking": True}
    name = plugin or "builtin:exit-code"
    if code == 0:
        return make_result(name, "PASS", row=row)
    item = {"id": f"static: {row}", "title": ui("pl_item_exit", row=row, code=code),
            "blocking": defaults["blocking"], "fixer": defaults["fixer"], "evidence": str(log)}
    return make_result(name, "FAIL", reason=ui("pl_reason_exit", code=code), items=[item], row=row)


def sarif_rule(failure):
    """(fájl, küszöb) a `sarif: <fájl> ≥ <súlyosság>` alakból, vagy None."""
    m = re.search(r"sarif:\s*`?([^`≥>]+?)`?\s*(?:≥|>=)\s*([A-Za-z]+)", failure or "", re.IGNORECASE)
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


def builtin_sarif(row, sarif_path, threshold, code, defaults=None, plugin=None):
    """`builtin:sarif` — a küszöb feletti találat tételenként (`static: <sor>: <szabály>
    <fájl:sor> (<súlyosság>)`), a küszöb alatti csak a riportba; olvashatatlan SARIF → ENV
    (az elemzés el sem indult). Visszaad: (result, a találatok listája vagy None)."""
    defaults = defaults or {"fixer": "as-implement-fixer", "blocking": True}
    name = plugin or "builtin:sarif"
    found = sarif_findings(sarif_path)
    if found is None:
        return make_result(name, "ENV", reason=ui("stc_c194", v1=Path(sarif_path).as_posix(), code=code),
                           row=row), None
    limit = SEVERITIES.index(threshold)
    above = [f for f in found if SEVERITIES.index(f[2]) >= limit]
    items = [{"id": f"static: {row}: {rule} {where} ({sev})", "title": msg or f"{rule} {where} ({sev})",
              "severity": sev,
              "location": where, "blocking": defaults["blocking"], "fixer": defaults["fixer"],
              "evidence": Path(sarif_path).as_posix()} for rule, where, sev, msg in above]
    artifacts = [Path(sarif_path).as_posix()]
    if items:
        below = len(found) - len(above)
        return make_result(name, "FAIL", reason=ui("stc_c197", v1=len(above), v2=threshold, v3=below),
                           items=items, artifacts=artifacts, row=row), found
    return make_result(name, "PASS", items=[], artifacts=artifacts, row=row), found


# ── CLI ─────────────────────────────────────────────────────────────────────────

def _main(argv):
    import argparse
    ap = argparse.ArgumentParser(prog="plugin_loader.py", description=ui("pl_h_desc"))
    sub = ap.add_subparsers(dest="cmd")
    p_list = sub.add_parser("list", help=ui("pl_h_list"))
    p_list.add_argument("--json", action="store_true")
    p_show = sub.add_parser("show", help=ui("pl_h_show"))
    p_show.add_argument("name")
    p_show.add_argument("--json", action="store_true")
    p_text = sub.add_parser("text", help=ui("pl_h_text"))
    p_text.add_argument("name")
    p_text.add_argument("key")
    for p in (p_list, p_show, p_text):
        p.add_argument("--conventions", default="conventions.md")
    args = ap.parse_args(argv)
    if not args.cmd:
        ap.print_help(sys.stderr)
        return 2
    root = project_root(args.conventions)
    if args.cmd == "list":
        rows, problems = [], []
        for name, places in sorted(discover(root).items()):
            try:
                p = load(name, root)
                rows.append(p.describe())
            except PluginError as e:
                problems.append(str(e))
                rows.append({"name": name, "kind": places[0][1], "source": places[0][0],
                             "dir": places[0][2].as_posix(), "error": str(e)})
        if args.json:
            print(json.dumps(rows, ensure_ascii=False, indent=2))
        else:
            for r in rows:
                flag = " analyzer" if r.get("analyzer") else ""
                print(f"{r['name']}\t{r['kind']}\t{r['source']}{flag}\t{r['dir']}"
                      + (f"\t✗ {r['error']}" if r.get("error") else ""))
        return 0
    try:
        p = load(args.name, root)
    except PluginError as e:
        print(ui("pl_error_prefix") + str(e), file=sys.stderr)
        return 2
    if args.cmd == "show":
        print(json.dumps(p.describe(), ensure_ascii=False, indent=2) if args.json else
              f"{p.name}\t{p.kind}\t{p.source}\t{p.dir.as_posix()}")
        return 0
    path, fallback = text_path(p, args.key)
    if path is None:
        print(ui("pl_no_text", name=p.name, key=args.key), file=sys.stderr)
        return 2
    if fallback:
        print(ui("pl_text_fallback", name=p.name, path=path.as_posix()), file=sys.stderr)
    print(path.as_posix())
    return 0


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))
