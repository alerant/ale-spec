#!/usr/bin/env python3
"""A pluginok betöltője — egy olvasó minden fogyasztónak (a `plugin-run.py`, az
`install-plugin`, az `/as-project-setup` plugin-fája).

**Kód és példány.** A plugin *kódja* a platform plugin-mappájában áll
(`<platform-scripts-mappa>/plugins/<kód>/`, a forrásfában `prompts/plugins/<kód>/`; az
`install-plugin` teszi oda): `plugin.json` (az adatlap) és a típus belépési pontja —
`run.py` (`command`), `mcp.md` (`mcp`), `agent.md` (`agent`) —, és a beállítás kérdés-sémája
(`setup.json`, a szövegei a `lang/{hu,en}/setup.json`-ban — a plugin egyetlen nyelvi mappája; a
`./alespec plugin setup` / `update` olvassa). A *példány* a projekté:
`.alespec-plugins/<NN>-<név>/config.json` (követett, a platformok közt közös):

    {"plugin": "<kód>", "enabled": true,
     "run":      [{"point": "validate_scan", "priority": 10}],
     "teardown": [{"point": "after_validate", "priority": 10}],
     "timeout":  1800,
     "plugin_settings": {...}}

A keret csak a saját mezőit olvassa (`plugin`, `enabled`, `run`, `teardown`, `timeout`,
`on_fatal`); a `plugin_settings` a pluginé. Az `on_fatal` (`stop` | `ask`, alap `stop`) csak a
`validate_scan`-en hat: `ask` mellett a példány `FAIL_FATAL`-ja nem állítja meg a validálást, a fázis
kérdez; más ponton kötött példánynál figyelmeztetés.

**A pont-katalógus** (`POINTS`): minden fázis `before_<fázis>` / `after_<fázis>` pontja és a
fázison belüli pontok; a nevek rögzítettek, és minden pont fut (a futásra és a takarításra is
köthető). A configban egy ismeretlen pont hiba (a példány minden ponton `FAIL_FATAL`, javasolt
névvel).

**A szerződés** (`contract: 1`): a bemenet `input.json`, a válasz `<out_dir>/result.json` —
a séma a scriptek mellett (`plugin-input.schema.json`, `plugin-result.schema.json`); a
`check_result` ugyanezt méri. A `command` plugin a keretből csak az `alespec_plugin.py`-t
importálhatja (`forbidden_imports`).

CLI:
    plugin_loader.py list [--json]          # a plugin-fa: fázis → pont → példányok sorrendben
    plugin_loader.py show <példány> [--json] # egy példány ellenőrzött leírása; hibánál exit 2
    plugin_loader.py catalog [--json]       # a pont-katalógus (minden pont fut, ✓)
    plugin_loader.py validate <kód-mappa>   # a kód ellenőrzése (adatlap, belépési pont, import)
    plugin_loader.py selftest <kód-mappa>   # a kód öntesztje: `action: check` a `defaults`-szal

Kilépő kód: 0 = rendben (a `selftest`-nél a környezet miatti `FAIL_FATAL` is, figyelmeztető
sorral) · 2 = hiba (a hiba megnevezésével).
"""

import ast
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from lang_keys import ui

CONTRACT = 1
KINDS = ("command", "mcp", "agent")
ENTRY = {"command": "run.py", "mcp": "mcp.md", "agent": "agent.md"}
SETUP_FILE = "setup.json"
OLD_SETUP_FILE = "setup_plugin.md"     # a régi, modell-olvasta interjú — ma hiba, a teendővel
SETUP_LANGS = ("hu", "en")
SETUP_SCHEMA = 1
# a kérdések típusai; a `key`: `null` (csak a motoré), `<kulcs>` / `<kulcs>.<alkulcs>` (a `plugin_settings`),
# `@run` / `@teardown` / `@on_fatal` / `@timeout` (a keret mezői), `conventions:<sor>` (a `conventions.md`
# referencia-sora), `file:instructions` (a példány `instructions.md`-je)
SETUP_TYPES = ("string", "url", "enum", "bool", "int", "list", "secret-name", "points")
SETUP_FRAMEWORK_KEYS = ("@run", "@teardown", "@on_fatal", "@timeout")
SETUP_CONVENTIONS_LINES = ("lld", "hld", "publish", "knowledge_base")
SETUP_FILE_KEYS = ("file:instructions",)
SETUP_MODEL_HINTS = ("instructions", "tools")
SETUP_DETECT = ("sonar_project_key", "sonar_scanner", "sonar_scanner_token", "project_name", "dev_url")
SETUP_QUESTION_FIELDS = ("id", "type", "key", "keys", "default", "choices", "sets", "required", "when", "shared",
                         "advanced", "pattern", "min", "max", "suffix", "item", "empty", "recommend", "priority",
                         "from_map", "model", "detect", "normalize")
SETUP_NORMALIZERS = ("jira-root",)   # a `normalize` értékei: a CLI a választ ezzel írja át (`jira_root`)
SETUP_ID_RE = re.compile(r"^(@[a-z_]+|[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)?|conventions:[a-z_]+|file:[a-z_]+)$")
STATUSES = ("PASS", "SKIPPED", "FAIL_FIXABLE", "FAIL_FATAL")
ACTIONS = ("run", "teardown", "check")
PROJECT_DIR = ".alespec-plugins"
CONFIG_NAME = "config.json"
RESULT_NAME = "result.json"
CODE_NAME_RE = re.compile(r"^[a-z][a-z0-9-]*$")
INSTANCE_RE = re.compile(r"^(\d{2})-([a-z][a-z0-9-]*)$")
INSTANCE_MAX = 40
DEFAULT_PRIORITY = 10
DEFAULT_TIMEOUT = 1800
SELFTEST_TIMEOUT = 120
FRAMEWORK_FIELDS = ("plugin", "enabled", "run", "teardown", "timeout", "on_fatal", "plugin_settings")
# `on_fatal`: mi legyen a `validate_scan` `FAIL_FATAL`-jánál — `stop` (alap: a validálás megáll) vagy
# `ask` (a fázis megkérdezi a Felhasználót: újrapróbálás · folytatás nélküle · megállás); más ponton nem hat
ON_FATAL = ("stop", "ask")
ON_FATAL_POINTS = ("validate_scan",)

# ── a pont-katalógus ────────────────────────────────────────────────────────────
# (fázis, pont) a futás sorrendjében; a nevek rögzítettek — a következő körök nem nevezik át
# őket, csak megvalósítják. A `plugins.md` ábrája ugyanezeket a neveket mutatja.
POINTS = (
    ("project_setup", "project_setup_sources"),
    ("cycle_open", "cycle_open_sources"), ("cycle_open", "after_cycle_open"),
    ("spec", "before_spec"), ("spec", "spec_sources"), ("spec", "spec_review"), ("spec", "after_spec"),
    ("plan_code", "before_plan_code"), ("plan_code", "plan_code_sources"), ("plan_code", "plan_code_review"),
    ("plan_code", "after_plan_code"),
    ("plan_test", "before_plan_test"), ("plan_test", "plan_test_sources"), ("plan_test", "plan_test_review"),
    ("plan_test", "after_plan_test"),
    ("tasks", "before_tasks"), ("tasks", "after_tasks"),
    ("analyze", "before_analyze"), ("analyze", "analyze_scan"), ("analyze", "after_analyze"),
    ("manual_test_plan", "after_manual_test_plan"),
    ("implement", "before_implement"), ("implement", "implement_sources"), ("implement", "implement_check"),
    ("implement", "after_implement"),
    ("validate", "before_validate"), ("validate", "validate_scan"), ("validate", "after_validate"),
    ("doc_sync", "before_doc_sync"), ("doc_sync", "doc_sync_scan"), ("doc_sync", "after_doc_sync"),
    ("merge_deploy_test", "before_merge_deploy_test"), ("merge_deploy_test", "before_deploy"),
    ("merge_deploy_test", "after_deploy"), ("merge_deploy_test", "after_merge_deploy_test"),
    ("create_pr", "before_create_pr"), ("create_pr", "after_create_pr"),
    ("merge", "before_merge"), ("merge", "after_merge"),
)
POINT_NAMES = tuple(p for _, p in POINTS)
PHASE_OF = {p: ph for ph, p in POINTS}

_HERE = Path(__file__).resolve().parent


class PluginError(Exception):
    """A kód vagy a példány hibája (a hívó `exit 2`-vel áll meg)."""


# ── a helyek ────────────────────────────────────────────────────────────────────

def scripts_dir():
    """A scriptek mappája (az `alespec_plugin.py` itt áll — a plugin `PYTHONPATH`-ja)."""
    return _HERE


def code_root():
    """A futó platform plugin-mappája: telepítve a scriptek mellett (`<scripts>/plugins/`), a
    forrásfában a `prompts/plugins/`; az `AS_PLUGIN_CODE_DIR` felülírja (tesztek)."""
    env = os.environ.get("AS_PLUGIN_CODE_DIR")
    if env:
        return Path(env)
    for d in (_HERE / "plugins", _HERE.parent / "plugins"):
        if d.is_dir():
            return d
    return _HERE / "plugins"


def project_root(start=None):
    """A projekt gyökere: a munkakönyvtárból felfelé az első mappa, amelyben a
    `conventions.md`, a `.alespec-plugins/` vagy a `.git` áll; ennek híján a munkakönyvtár."""
    here = Path(start or Path.cwd()).resolve()
    for d in (here, *here.parents):
        if (d / "conventions.md").is_file() or (d / PROJECT_DIR).is_dir() or (d / ".git").exists():
            return d
    return here


def framework_modules():
    """A keret belső Python-moduljai (a scriptek mappájának `.py` fájljai) — a plugin ezek
    közül csak az `alespec_plugin`-t importálhatja."""
    return {p.stem.replace("-", "_") for p in _HERE.glob("*.py")} - {"alespec_plugin"}


_CYCLE_RE = re.compile(r"cycle-0*(\d+(?:\.\d+)?)(?![\d.]\d)(_priority(?=_))?")


def cycle_token(*candidates):
    """`cycle-NN` az első olyan útvonalból/névből, amelyben van; különben None. Az előrevett
    ciklus (`cycle-13_priority_x`) `cycle-13-priority`."""
    for c in candidates:
        if not c:
            continue
        m = _CYCLE_RE.search(str(c))
        if m:
            whole, _, sub = m.group(1).partition(".")
            return (f"cycle-{int(whole):02d}" + (f".{int(sub)}" if sub else "")
                    + ("-priority" if m.group(2) else ""))
    return None


# ── a kód ───────────────────────────────────────────────────────────────────────

class Code:
    """Egy telepített (vagy forrásbeli) plugin kódja, ellenőrizve."""

    def __init__(self, directory, manifest):
        self.dir = Path(directory)
        self.manifest = manifest
        self.name = manifest["name"]
        self.type = manifest["type"]
        self.version = str(manifest["version"])
        self.description = manifest["description"]
        self.defaults = manifest.get("defaults") or {}
        self.entry = self.dir / ENTRY[self.type]
        self.has_setup = (self.dir / SETUP_FILE).is_file()
        self.setup = None           # a `setup.json` (a `validate_code` tölti be)

    def default_timeout(self):
        t = self.defaults.get("timeout")
        return t if isinstance(t, int) and t > 0 else DEFAULT_TIMEOUT

    def default_config(self):
        """Egy új példány első `config.json`-ja (az `/as-project-setup` és az önteszt)."""
        d = self.defaults
        cfg = {"plugin": self.name, "enabled": True,
               "run": [dict(x) for x in d.get("run") or []],
               "teardown": [dict(x) for x in d.get("teardown") or []]}
        if isinstance(d.get("timeout"), int):
            cfg["timeout"] = d["timeout"]
        cfg["plugin_settings"] = dict(d.get("plugin_settings") or {})
        return cfg

    def describe(self):
        return {"name": self.name, "type": self.type, "version": self.version,
                "description": self.description, "dir": self.dir.as_posix(),
                "setup": self.has_setup, "defaults": self.defaults}


def _bindings_problems(entries, where, kind):
    """(hibák, figyelmeztetések) egy `run` / `teardown` listára."""
    errors, warnings = [], []
    if entries is None:
        return errors, warnings
    if not isinstance(entries, list):
        return [ui("pl_bind_not_list", field=kind, where=where)], warnings
    for n, e in enumerate(entries, 1):
        if not isinstance(e, dict) or not isinstance(e.get("point"), str):
            errors.append(ui("pl_bind_bad", field=kind, n=n, where=where))
            continue
        pr = e.get("priority", DEFAULT_PRIORITY)
        if not isinstance(pr, int) or isinstance(pr, bool):
            errors.append(ui("pl_bind_priority", field=kind, n=n, where=where))
        point = e["point"]
        if point not in POINT_NAMES:
            near = difflib.get_close_matches(point, POINT_NAMES, n=1)
            errors.append(ui("pl_point_unknown", point=point, where=where,
                             hint=(ui("pl_point_hint", name=near[0]) if near else ""),
                             valid=", ".join(POINT_NAMES)))
    return errors, warnings


def validate_code(directory, setup=False):
    """A kód ellenőrzése: `Code`, vagy `PluginError` a hiba megnevezésével. A `setup=True` a beállítás
    sémáját is méri (`validate` parancs, a telepítő, a `./alespec plugin`); a futás szerződése a
    `plugin.json` és a belépési pont — a séma nélküli kód fut."""
    directory = Path(directory).resolve()
    path = directory / "plugin.json"
    if not path.is_file():
        raise PluginError(ui("pl_no_manifest", path=path.as_posix()))
    try:
        m = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise PluginError(ui("pl_bad_json", path=path.as_posix(), err=e))
    if not isinstance(m, dict):
        raise PluginError(ui("pl_bad_json", path=path.as_posix(), err="{…}"))
    contract = m.get("contract")
    if contract != CONTRACT:
        raise PluginError(ui("pl_contract", path=path.as_posix(), got=contract, want=CONTRACT))
    for field in ("name", "type", "version", "description"):
        if not isinstance(m.get(field), str) or not m[field].strip():
            raise PluginError(ui("pl_missing_field", field=field, path=path.as_posix()))
    if not CODE_NAME_RE.match(m["name"]):
        raise PluginError(ui("pl_bad_name", name=m["name"]))
    if m["name"] != directory.name:
        raise PluginError(ui("pl_name_mismatch", got=m["name"], want=directory.name, path=path.as_posix()))
    if m["type"] not in KINDS:
        raise PluginError(ui("pl_unknown_type", type=m["type"], path=path.as_posix(), types=" · ".join(KINDS)))
    if not m["description"].isascii():
        raise PluginError(ui("pl_desc_ascii", path=path.as_posix()))
    d = m.get("defaults", {})
    if not isinstance(d, dict):
        raise PluginError(ui("pl_bad_defaults", path=path.as_posix(), why="defaults"))
    for kind in ("run", "teardown"):
        errors, _ = _bindings_problems(d.get(kind), path.as_posix(), kind)
        if errors:
            raise PluginError(errors[0])
    if "timeout" in d and (not isinstance(d["timeout"], int) or d["timeout"] <= 0):
        raise PluginError(ui("pl_bad_defaults", path=path.as_posix(), why="timeout"))
    if not isinstance(d.get("plugin_settings", {}), dict):
        raise PluginError(ui("pl_bad_defaults", path=path.as_posix(), why="plugin_settings"))
    entry = directory / ENTRY[m["type"]]
    if not entry.is_file():
        raise PluginError(ui("pl_no_entry", type=m["type"], file=entry.as_posix()))
    others = [ENTRY[k] for k in KINDS if k != m["type"] and (directory / ENTRY[k]).is_file()]
    if others:
        raise PluginError(ui("pl_extra_entry", type=m["type"], files=", ".join(others), path=directory.as_posix()))
    _check_lang_dir(directory)
    bad = forbidden_imports(directory)
    if bad:
        f, line, mod = bad[0]
        raise PluginError(ui("pl_internal_import", file=f, line=line, module=mod))
    code = Code(directory, m)
    if setup:
        code.setup = validate_setup(directory, m)
    return code


def _check_lang_dir(directory):
    """A plugin egészében angol; egyetlen nyelvi mappája a beállítás szövegeié:
    `lang/{hu,en}/setup.json`, más fájl nem állhat benne."""
    lang_dir = directory / "lang"
    if not lang_dir.is_dir():
        return
    allowed = {f"lang/{code}/{SETUP_FILE}" for code in SETUP_LANGS}
    for f in sorted(lang_dir.rglob("*")):
        rel = f.relative_to(directory).as_posix()
        if f.is_file() and rel not in allowed:
            raise PluginError(ui("pl_lang_dir", path=f.as_posix()))


def _setup_error(path, why):
    return PluginError(ui("pl_setup_bad", path=path.as_posix(), why=why))


def setup_text(directory, lang_code):
    """A `lang/<nyelv>/setup.json` szövegei (dict); hiányzó fájlnál az angol."""
    for code in (lang_code, "en"):
        path = Path(directory) / "lang" / (code or "en") / SETUP_FILE
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
    return {}


def validate_setup(directory, manifest):
    """A beállítás kérdés-sémája (`setup.json`) és a két nyelvi szövege: a séma dict-je, vagy
    `PluginError`. A régi interjú (`setup_plugin.md`, séma nélkül) hiba, a teendővel."""
    directory = Path(directory)
    path = directory / SETUP_FILE
    if not path.is_file():
        if (directory / OLD_SETUP_FILE).is_file():
            raise PluginError(ui("pl_setup_old", code=manifest.get("name", directory.name), path=directory.as_posix()))
        raise PluginError(ui("pl_setup_missing", path=path.as_posix()))
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise PluginError(ui("pl_bad_json", path=path.as_posix(), err=e))
    if not isinstance(data, dict) or data.get("schema") != SETUP_SCHEMA:
        raise _setup_error(path, f"schema != {SETUP_SCHEMA}")
    questions = data.get("questions")
    if not isinstance(questions, list):
        raise _setup_error(path, "questions")
    settings = ((manifest.get("defaults") or {}).get("plugin_settings") or {})
    known = []
    fanout = data.get("fanout")
    fan_keys = set()
    if fanout is not None:
        if not isinstance(fanout, dict) or fanout.get("type") != "enum" or not fanout.get("id") \
                or not isinstance(fanout.get("choices"), list) or not isinstance(fanout.get("instances"), dict):
            raise _setup_error(path, "fanout")
        for choice in fanout["choices"]:
            specs = fanout["instances"].get(choice)
            if choice not in fanout["instances"] and fanout.get("default") != choice and choice != "both":
                raise _setup_error(path, f"fanout.instances.{choice}")
            for spec in specs or []:
                if not isinstance(spec, dict) or not CODE_NAME_RE.match(str(spec.get("name", ""))):
                    raise _setup_error(path, f"fanout.instances.{choice}.name")
                for key in (spec.get("set") or {}):
                    fan_keys.add(key)
                    if not key.startswith("@") and key.split(".")[0] not in settings:
                        raise _setup_error(path, f"fanout.instances.{choice}.set.{key}")
        known.append(fanout["id"])
    for n, q in enumerate(questions, 1):
        if not isinstance(q, dict):
            raise _setup_error(path, f"questions[{n}]")
        qid = q.get("id")
        where = f"questions[{n}] ({qid})"
        if not isinstance(qid, str) or not SETUP_ID_RE.match(qid) or qid in known:
            raise _setup_error(path, f"{where}: id")
        extra = sorted(set(q) - set(SETUP_QUESTION_FIELDS))
        if extra:
            raise _setup_error(path, f"{where}: {', '.join(extra)}")
        if q.get("type") not in SETUP_TYPES:
            raise _setup_error(path, f"{where}: type")
        if "normalize" in q and (q["type"] != "url" or q["normalize"] not in SETUP_NORMALIZERS):
            raise _setup_error(path, f"{where}: normalize")
        if q["type"] == "enum" and (not isinstance(q.get("choices"), list) or not q["choices"]):
            raise _setup_error(path, f"{where}: choices")
        if q["type"] == "secret-name" and not re.match(r"^[A-Z][A-Z0-9_]*$", str(q.get("suffix", ""))):
            raise _setup_error(path, f"{where}: suffix")
        if q.get("sets"):
            if q["type"] != "enum" or set(q["sets"]) - set(q["choices"]):
                raise _setup_error(path, f"{where}: sets")
            for values in q["sets"].values():
                for key in values:
                    if key.split(".")[0] not in settings:
                        raise _setup_error(path, f"{where}: sets.{key}")
        targets = q.get("keys") or ([q["key"]] if "key" in q else [None if q.get("sets") else qid])
        for key in targets:
            if key is None:
                continue
            if key.startswith("@"):
                if key not in SETUP_FRAMEWORK_KEYS:
                    raise _setup_error(path, f"{where}: {key}")
            elif key.startswith("conventions:"):
                if key.split(":", 1)[1] not in SETUP_CONVENTIONS_LINES:
                    raise _setup_error(path, f"{where}: {key}")
            elif key.startswith("file:"):
                if key not in SETUP_FILE_KEYS:
                    raise _setup_error(path, f"{where}: {key}")
            elif key.split(".")[0] not in settings and not q.get("required"):
                # alapérték nélküli kulcs csak kötelező kérdésként (pl. az `agent` `subagent`-je)
                raise _setup_error(path, f"{where}: {key} ∉ plugin_settings")
        for dep in (q.get("when") or {}):
            if dep not in known and dep not in settings and dep not in fan_keys and not dep.startswith("@"):
                raise _setup_error(path, f"{where}: when.{dep}")
        if q.get("model") and q["model"] not in SETUP_MODEL_HINTS:
            raise _setup_error(path, f"{where}: model")
        if q.get("detect") and q["detect"] not in SETUP_DETECT:
            raise _setup_error(path, f"{where}: detect")
        if q.get("pattern"):
            try:
                re.compile(q["pattern"])
            except re.error:
                raise _setup_error(path, f"{where}: pattern")
        for p in (q.get("recommend") or []):
            if p not in POINT_NAMES:
                raise _setup_error(path, f"{where}: recommend.{p}")
        known.append(qid)
    if any(q.get("key", q["id"]) == "file:instructions" for q in questions) \
            and not isinstance(data.get("instructions_template"), str):
        raise _setup_error(path, "instructions_template")
    # a két nyelvi szöveg: minden kérdésnek címe, minden választásnak felirata
    for code in SETUP_LANGS:
        tpath = directory / "lang" / code / SETUP_FILE
        if not tpath.is_file():
            raise PluginError(ui("pl_setup_text_missing", path=tpath.as_posix()))
        try:
            text = json.loads(tpath.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise PluginError(ui("pl_bad_json", path=tpath.as_posix(), err=e))
        if not isinstance(text, dict) or not isinstance(text.get("intro"), str):
            raise _setup_error(tpath, "intro")
        qtext = text.get("questions") or {}
        items = list(questions) + ([fanout] if fanout else [])
        for q in items:
            t = qtext.get(q["id"]) if q is not fanout else text.get("fanout")
            if not isinstance(t, dict) or not t.get("label") or not t.get("help"):
                raise _setup_error(tpath, f"{q['id']}: label / help")
            if q.get("type") == "enum":
                missing = [c for c in q["choices"] if c not in (t.get("choices") or {})]
                if missing:
                    raise _setup_error(tpath, f"{q['id']}: choices {', '.join(map(str, missing))}")
    return data


def forbidden_imports(directory):
    """[(fájl, sor, modul)] — a plugin `.py` fájljaiban a keret belső moduljainak importja."""
    banned = framework_modules()
    out = []
    for f in sorted(Path(directory).rglob("*.py")):
        if "__pycache__" in f.parts:
            continue
        try:
            tree = ast.parse(f.read_text(encoding="utf-8"), filename=str(f))
        except (SyntaxError, OSError, UnicodeDecodeError) as e:
            out.append((f.as_posix(), getattr(e, "lineno", 0) or 0, f"<syntax: {e}>"))
            continue
        for node in ast.walk(tree):
            mods = []
            if isinstance(node, ast.Import):
                mods = [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                mods = [node.module.split(".")[0]]
            elif (isinstance(node, ast.Call) and getattr(node.func, "attr", getattr(node.func, "id", ""))
                  in ("import_module", "__import__") and node.args
                  and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)):
                mods = [node.args[0].value.split(".")[0]]
            for mod in mods:
                if mod in banned:
                    out.append((f.as_posix(), node.lineno, mod))
    return out


def installed_codes(root=None):
    """{név: Code vagy PluginError} — a futó platform plugin-mappájának kódjai."""
    base = Path(root) if root else code_root()
    out = {}
    if not base.is_dir():
        return out
    for d in sorted(p for p in base.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))):
        try:
            out[d.name] = validate_code(d)
        except PluginError as e:
            out[d.name] = e
    return out


def load_code(name, root=None):
    base = Path(root) if root else code_root()
    d = base / name
    if not d.is_dir():
        raise PluginError(ui("pl_code_missing", code=name))
    return validate_code(d)


# ── a példány ───────────────────────────────────────────────────────────────────

class Instance:
    """Egy példány (`.alespec-plugins/<NN>-<név>/`): a config, a kód, a hibák és a
    figyelmeztetések. A hibás példány minden ponton `FAIL_FATAL`."""

    def __init__(self, directory):
        self.dir = Path(directory)
        self.name = self.dir.name
        self.config = {}
        self.code = None
        self.errors, self.warnings = [], []
        self.enabled = False
        self.timeout = DEFAULT_TIMEOUT
        self.on_fatal = "stop"

    @property
    def number(self):
        m = INSTANCE_RE.match(self.name)
        return m.group(1) if m else None

    def bindings(self, kind):
        out = []
        for e in self.config.get(kind) or []:
            if isinstance(e, dict) and isinstance(e.get("point"), str):
                pr = e.get("priority", DEFAULT_PRIORITY)
                out.append((e["point"], pr if isinstance(pr, int) and not isinstance(pr, bool)
                            else DEFAULT_PRIORITY))
        return out

    def points(self, kind):
        return [p for p, _ in self.bindings(kind)]

    def priority(self, point, kind="run"):
        for p, pr in self.bindings(kind):
            if p == point:
                return pr
        return DEFAULT_PRIORITY

    @property
    def type(self):
        return self.code.type if self.code else None

    @property
    def code_name(self):
        return self.config.get("plugin") if isinstance(self.config.get("plugin"), str) else None

    def describe(self):
        return {"name": self.name, "dir": self.dir.as_posix(), "code": self.code_name,
                "type": self.type, "enabled": self.enabled, "run": self.bindings("run"),
                "teardown": self.bindings("teardown"), "timeout": self.timeout, "on_fatal": self.on_fatal,
                "errors": self.errors, "warnings": self.warnings}


def load_instance(directory, codes_root=None):
    inst = Instance(directory)
    where = (Path(PROJECT_DIR) / inst.name / CONFIG_NAME).as_posix()
    if not INSTANCE_RE.match(inst.name) or len(inst.name) > INSTANCE_MAX:
        inst.errors.append(ui("pl_instance_name", name=inst.name, max=INSTANCE_MAX))
    path = inst.dir / CONFIG_NAME
    if not path.is_file():
        inst.errors.append(ui("pl_no_config", path=where))
        return inst
    try:
        cfg = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        inst.errors.append(ui("pl_bad_json", path=where, err=e))
        return inst
    if not isinstance(cfg, dict):
        inst.errors.append(ui("pl_bad_json", path=where, err="{…}"))
        return inst
    inst.config = cfg
    enabled = cfg.get("enabled", True)
    if not isinstance(enabled, bool):
        inst.errors.append(ui("pl_cfg_field", field="enabled", where=where, want="true | false"))
        enabled = False
    inst.enabled = enabled
    code = cfg.get("plugin")
    if not isinstance(code, str) or not CODE_NAME_RE.match(code):
        inst.errors.append(ui("pl_cfg_field", field="plugin", where=where, want="<code name>"))
    else:
        try:
            inst.code = load_code(code, codes_root)
        except PluginError as e:
            inst.errors.append(str(e))
    for kind in ("run", "teardown"):
        errs, warns = _bindings_problems(cfg.get(kind) or [], where, kind)
        inst.errors += errs
        inst.warnings += warns
    t = cfg.get("timeout")
    if t is None:
        inst.timeout = inst.code.default_timeout() if inst.code else DEFAULT_TIMEOUT
    elif isinstance(t, int) and not isinstance(t, bool) and t > 0:
        inst.timeout = t
    else:
        inst.errors.append(ui("pl_cfg_field", field="timeout", where=where, want="<seconds>"))
    of = cfg.get("on_fatal")
    if of is not None:
        if of not in ON_FATAL:
            inst.errors.append(ui("pl_cfg_field", field="on_fatal", where=where, want=" | ".join(ON_FATAL)))
        else:
            inst.on_fatal = of
            if of != "stop" and not any(p in ON_FATAL_POINTS for p in inst.points("run")):
                inst.warnings.append(ui("pl_on_fatal_point", where=where, value=of,
                                        points=", ".join(ON_FATAL_POINTS)))
    if not isinstance(cfg.get("plugin_settings", {}), dict):
        inst.errors.append(ui("pl_cfg_field", field="plugin_settings", where=where, want="{…}"))
    return inst


def instances(root=None, codes_root=None):
    """A projekt példányai, a mappanév sorrendjében."""
    base = Path(root or project_root()) / PROJECT_DIR
    if not base.is_dir():
        return []
    return [load_instance(d, codes_root) for d in sorted(p for p in base.iterdir() if p.is_dir()
                                                         and not p.name.startswith("."))]


def bound(insts, point, kind="run"):
    """A pont bekötött, bekapcsolt példányai a futás sorrendjében: `priority`, majd a név."""
    out = [i for i in insts if i.enabled and point in i.points(kind)]
    return sorted(out, key=lambda i: (i.priority(point, kind), i.name))


# ── a válasz ellenőrzése ────────────────────────────────────────────────────────

def _inside(path, folder):
    try:
        Path(path).resolve().relative_to(Path(folder).resolve())
        return True
    except ValueError:
        return False


def check_result(path, out_dir):
    """(adat, hiba) — a `result.json` a szerződéshez mérve (`plugin-result.schema.json`); a
    hiba szövege a megnevezés (az érvénytelen válasz `FAIL_FATAL`)."""
    path = Path(path)
    if not path.is_file():
        return None, ui("pl_res_missing", path=path.as_posix())
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return None, ui("pl_res_json", path=path.as_posix(), err=e)
    if not isinstance(data, dict):
        return None, ui("pl_res_json", path=path.as_posix(), err="{…}")
    if data.get("contract") != CONTRACT:
        return None, ui("pl_res_contract", got=data.get("contract"), want=CONTRACT)
    status = data.get("status")
    if status not in STATUSES:
        return None, ui("pl_res_status", got=status, all=" · ".join(STATUSES))
    if not isinstance(data.get("message"), str) or not data["message"].strip():
        return None, ui("pl_res_message")
    items = data.get("items", [])
    if not isinstance(items, list):
        return None, ui("pl_res_items")
    for n, it in enumerate(items, 1):
        if not isinstance(it, dict):
            return None, ui("pl_res_item", n=n, field="{…}")
        for f in ("id", "text"):
            if not isinstance(it.get(f), str) or not it[f].strip():
                return None, ui("pl_res_item", n=n, field=f)
    if status in ("PASS", "SKIPPED") and items:
        return None, ui("pl_res_items_on_pass", status=status)
    if status == "FAIL_FIXABLE" and not items:
        return None, ui("pl_res_fixable_empty")
    reports = data.get("reports", [])
    if not isinstance(reports, list) or not all(isinstance(r, str) and r for r in reports):
        return None, ui("pl_res_reports")
    for r in reports:
        if Path(r).is_absolute() or not _inside(Path(out_dir) / r, out_dir):
            return None, ui("pl_res_report_outside", path=r)
    if "instructions" in data and not isinstance(data["instructions"], str):
        return None, ui("pl_res_instructions")
    warnings = data.get("warnings", [])
    if not isinstance(warnings, list) or not all(isinstance(w, str) and w.strip() for w in warnings):
        return None, ui("pl_res_warnings")
    data["items"], data["reports"], data["warnings"] = items, reports, warnings
    return data, None


def fatal(message, instructions=None):
    """A keret által előállított `FAIL_FATAL` válasz (a plugin nem futott, vagy érvénytelen
    választ adott)."""
    out = {"contract": CONTRACT, "status": "FAIL_FATAL", "message": message, "items": [], "reports": []}
    if instructions:
        out["instructions"] = instructions
    return out


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# ── a `command` futtatása ───────────────────────────────────────────────────────

def plugin_env(input_path):
    env = dict(os.environ)
    env["AS_INPUT"] = Path(input_path).resolve().as_posix()
    env["PYTHONPATH"] = scripts_dir().as_posix() + (os.pathsep + env["PYTHONPATH"]
                                                    if env.get("PYTHONPATH") else "")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env.setdefault("PYTHONIOENCODING", "utf-8")
    return env


def run_command(code, input_path, cwd, timeout):
    """A `run.py` ugyanazzal a Pythonnal. (kilépő kód vagy None időtúllépésnél, kimenet)."""
    try:
        proc = subprocess.run([sys.executable, str(code.entry)], cwd=str(cwd), env=plugin_env(input_path),
                              capture_output=True, text=True, encoding="utf-8", errors="replace",
                              timeout=timeout, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or "") if isinstance(e.stdout, str) else ""
        return None, out
    except OSError as e:
        return -1, str(e)
    return proc.returncode, (proc.stdout or "") + (proc.stderr or "")


# ── az önteszt ──────────────────────────────────────────────────────────────────

def selftest(directory):
    """(rendben?, sor) — `action: check` a `defaults`-szal, egy ideiglenes projektben. A
    kód bukik: érvénytelen válasz, összeomlás, időtúllépés, belső import, régi szerződés.
    A környezet miatti `FAIL_FATAL` nem bukás — a sor a figyelmeztetés az `instructions`-szel.
    Az `mcp` és az `agent` típusnak futó önteszt nincs (a script nem hívhatja): az alak a mérce."""
    try:
        code = validate_code(directory)
    except PluginError as e:
        return False, str(e)
    if code.type != "command":
        return True, ui("pl_selftest_shape", name=code.name, type=code.type)
    tmp = Path(tempfile.mkdtemp(prefix="alespec-selftest-"))
    try:
        out_rel = "selftest-out"
        cfg = code.default_config()
        data = {"contract": CONTRACT,
                "plugin": {"name": "<instance>", "code": code.name, "type": code.type, "version": code.version},
                "action": "check", "project_root": tmp.as_posix(), "out_dir": out_rel,
                "code_dir": code.dir.resolve().as_posix(), "config": cfg}
        (tmp / out_rel).mkdir(parents=True)
        inp = tmp / out_rel / "input.json"
        write_json(inp, data)
        rc, output = run_command(code, inp, tmp, SELFTEST_TIMEOUT)
        if rc is None:
            return False, ui("pl_selftest_timeout", name=code.name, timeout=SELFTEST_TIMEOUT)
        res, problem = check_result(tmp / out_rel / RESULT_NAME, tmp / out_rel)
        if problem:
            tail = "\n".join(output.strip().splitlines()[-5:])
            return False, ui("pl_selftest_invalid", name=code.name, why=problem) + (f"\n{tail}" if tail else "")
        if res["status"] == "FAIL_FIXABLE":
            return False, ui("pl_selftest_fixable", name=code.name)
        if res["status"] == "FAIL_FATAL" and "plugin update" in (res.get("instructions") or ""):
            # a hiba a beállításé (a `defaults` szerepe még nincs megadva — egy több szerepű kódnál ez a rend),
            # nem a gépé: a példány adja (élő próba: a „nem futna ezen a gépen” telepítéskor ijesztett)
            return True, ui("pl_selftest_config", name=code.name, message=res["message"])
        if res["status"] == "FAIL_FATAL":
            return True, ui("pl_selftest_env", name=code.name, message=res["message"],
                            instructions=res.get("instructions") or "—")
        return True, ui("pl_selftest_ok", name=code.name, status=res["status"], message=res["message"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ── a plugin-fa ─────────────────────────────────────────────────────────────────

def tree(root=None, codes_root=None):
    """A plugin-fa szövege: fázis → pont → példányok sorrendben (példány (kód, típus)), a
    kikapcsolt, a még nem futó és a hibás pont jelölésével; alatta a példány nélküli kódok."""
    insts = instances(root, codes_root)
    codes = installed_codes(codes_root)
    lines = []

    def label(i):
        return f"{i.name} ({i.code_name or '?'}, {i.type or '?'})"

    def marks(i, point, kind):
        m = []
        if not i.enabled:
            m.append(ui("pl_tree_disabled"))
        if i.errors:
            m.append(ui("pl_tree_error"))
        return (" — " + ", ".join(m)) if m else ""

    used_points = {p for i in insts for k in ("run", "teardown") for p in i.points(k)}
    for phase in dict.fromkeys(ph for ph, _ in POINTS):
        pts = [p for ph, p in POINTS if ph == phase]
        shown = [p for p in pts if p in used_points]
        if not shown:
            continue
        lines.append(phase.upper())
        width = max(len(p) for p in shown) + 2
        for p in shown:
            run = sorted([i for i in insts if p in i.points("run")], key=lambda i: (i.priority(p), i.name))
            td = sorted([i for i in insts if p in i.points("teardown")],
                        key=lambda i: (i.priority(p, "teardown"), i.name))
            head = f"  {p + ':':<{width}}"
            if not run and not td:
                lines.append(head + "—")
                continue
            first = True
            for n, i in enumerate(run, 1):
                lines.append((head if first else " " * len(head)) + f"{n}. {label(i)}{marks(i, p, 'run')}")
                first = False
            for i in td:
                lines.append((head if first else " " * len(head)) + f"teardown: {label(i)}"
                             + marks(i, p, "teardown"))
                first = False
    unknown = [(i, p) for i in insts for k in ("run", "teardown") for p in i.points(k) if p not in POINT_NAMES]
    if unknown:
        lines.append("?")
        for i, p in unknown:
            near = difflib.get_close_matches(p, POINT_NAMES, n=1)
            lines.append(f"  {p}:  {i.name} — {ui('pl_tree_bad_point')}" + (f" ({near[0]}?)" if near else ""))
    unbound = [i for i in insts if not i.points("run") and not i.points("teardown")]
    if unbound:
        lines.append(ui("pl_tree_unbound"))
        for i in unbound:
            lines.append(f"  {label(i)}" + (" — " + ui("pl_tree_disabled") if not i.enabled else ""))
    for i in insts:
        for e in i.errors:
            lines.append(f"✗ {i.name}: {e}")
        for w in i.warnings:
            lines.append(f"⚠ {i.name}: {w}")
    used_codes = {i.code_name for i in insts}
    free = [n for n, c in codes.items() if n not in used_codes]
    if free:
        lines.append(ui("pl_tree_codes"))
        for n in free:
            c = codes[n]
            if isinstance(c, PluginError):
                lines.append(f"  {n} — ✗ {c}")
            else:
                lines.append(f"  {n} ({c.type}, {c.version}) — {ui('pl_tree_no_instance')}")
    if not lines:
        lines.append(ui("pl_tree_empty"))
    # A keret további gyári pluginjai: a projekt csak a telepítettek kódját látja — a többit a
    # keret repójának `install-plugin`-ja listázza és telepíti (a lépések szó szerint).
    proj = Path(root).resolve() if root else Path.cwd()
    from lang_keys import commands
    lines.append("")
    lines.append(commands(ui("pl_tree_more", path=proj.as_posix())))
    return "\n".join(lines)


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
    p_cat = sub.add_parser("catalog", help=ui("pl_h_catalog"))
    p_cat.add_argument("--json", action="store_true")
    p_val = sub.add_parser("validate", help=ui("pl_h_validate"))
    p_val.add_argument("dir")
    p_st = sub.add_parser("selftest", help=ui("pl_h_selftest"))
    p_st.add_argument("dir")
    args = ap.parse_args(argv)
    if not args.cmd:
        ap.print_help(sys.stderr)
        return 2
    if args.cmd == "catalog":
        rows = [{"phase": ph, "point": p, "implemented": True} for ph, p in POINTS]
        if args.json:
            print(json.dumps(rows, indent=2))
        else:
            for r in rows:
                print(f"{r['phase']}\t{r['point']}" + ("\t✓" if r["implemented"] else ""))
        return 0
    if args.cmd == "validate":
        try:
            c = validate_code(args.dir, setup=True)
        except PluginError as e:
            print(ui("pl_error_prefix") + str(e), file=sys.stderr)
            return 2
        print(ui("pl_valid", name=c.name, type=c.type, version=c.version))
        return 0
    if args.cmd == "selftest":
        ok, line = selftest(args.dir)
        print(line, file=sys.stdout if ok else sys.stderr)
        return 0 if ok else 2
    root = project_root()
    if args.cmd == "list":
        insts = instances(root)
        if args.json:
            print(json.dumps({"instances": [i.describe() for i in insts],
                              "codes": {n: (c.describe() if isinstance(c, Code) else {"error": str(c)})
                                        for n, c in installed_codes().items()}},
                             ensure_ascii=False, indent=2))
        else:
            print(tree(root))
        return 0
    d = root / PROJECT_DIR / args.name
    if not d.is_dir():
        print(ui("pl_error_prefix") + ui("pl_no_instance", name=args.name), file=sys.stderr)
        return 2
    inst = load_instance(d)
    if args.json:
        print(json.dumps(inst.describe(), ensure_ascii=False, indent=2))
    else:
        print(f"{inst.name}\t{inst.code_name}\t{inst.type}\t"
              + (ui("pl_tree_disabled") if not inst.enabled else ui("pl_tree_enabled")))
        for e in inst.errors:
            print(f"✗ {e}")
        for w in inst.warnings:
            print(f"⚠ {w}")
    return 2 if inst.errors else 0


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))
