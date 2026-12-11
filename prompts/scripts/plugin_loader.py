#!/usr/bin/env python3
"""The plugin loader: one reader for every consumer (`plugin-run.py`, `install-plugin` and the plugin tree of
`/as-project-setup`).

**Code and instance.** Both belong to the project, shared by every agent installed in it (the code has nothing
agent-specific). A plugin's *code* lives in `.alespec-plugins/src/<code>/` (`prompts/plugins/<code>/` in the
source tree; `install-plugin` puts it there): `plugin.json` (the manifest), the entry point for its type (`run.py` for `command`, `mcp.md` for `mcp`,
`agent.md` for `agent`) and the setup question schema (`setup.json`, with its texts in `lang/{hu,en}/setup.json`,
the plugin's only language directory; read by `./alespec plugin setup` / `update`). The *instance* is
`.alespec-plugins/instance/<NN>-<name>/config.json` (tracked); the old layout (instances right under
`.alespec-plugins/`) is an error, `./alespec plugin migrate` moves them:

    {"plugin": "<code>", "enabled": true,
     "run":      [{"point": "validate_scan", "priority": 10}],
     "teardown": [{"point": "after_validate", "priority": 10}],
     "timeout":  1800,
     "plugin_settings": {...}}

The framework reads only its own fields (`plugin`, `enabled`, `run`, `teardown`, `timeout`, `on_fatal`);
`plugin_settings` belongs to the plugin. `on_fatal` (`stop` | `ask`, default `stop`) only affects `validate_scan`:
with `ask`, an instance's `FAIL_FATAL` does not stop validation and the phase asks instead; on an instance bound
to any other point it produces a warning.

**The point catalog** (`POINTS`): every phase's `before_<phase>` / `after_<phase>` points plus the points inside
the phase. The names are fixed and every point runs (it can be bound for both run and teardown). An unknown point
in a config is an error (the instance is `FAIL_FATAL` on every point, with a suggested name).

**The contract** (`contract: 1`): the input is `input.json`, the response is `<out_dir>/result.json`, with the
schemas next to the scripts (`plugin-input.schema.json`, `plugin-result.schema.json`); `check_result` checks the
same thing. A `command` plugin may import only `alespec_plugin.py` from the framework (`forbidden_imports`).

CLI:
    plugin_loader.py list [--json]           # the plugin tree: phase -> point -> instances in order
    plugin_loader.py show <instance> [--json] # a checked description of one instance; exit 2 on error
    plugin_loader.py catalog [--json]        # the point catalog (every point runs, ✓)
    plugin_loader.py validate <code-dir>     # check the code (manifest, entry point, imports)
    plugin_loader.py selftest <code-dir>     # self-test of the code: `action: check` with the `defaults`

Exit code: 0 = OK (for `selftest` also an environment-caused `FAIL_FATAL`, with a warning line) · 2 = error
(naming the error).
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
SUMMARY_MAX = 48            # `summary` in plugin.json: a few words, shown next to the code in lists and menus
ENTRY = {"command": "run.py", "mcp": "mcp.md", "agent": "agent.md"}
SETUP_FILE = "setup.json"
OLD_SETUP_FILE = "setup_plugin.md"     # the old model-read interview; now an error, with the fix
SETUP_LANGS = ("hu", "en")
SETUP_SCHEMA = 1
# the question types; `key` is: `null` (engine-only), `<key>` / `<key>.<subkey>` (in `plugin_settings`),
# `@run` / `@teardown` / `@on_fatal` / `@timeout` (framework fields), `conventions:<line>` (a reference line in
# `conventions.md`), `file:instructions` (the instance's `instructions.md`)
SETUP_TYPES = ("string", "url", "enum", "bool", "int", "list", "secret-name", "points")
SETUP_FRAMEWORK_KEYS = ("@run", "@teardown", "@on_fatal", "@timeout")
SETUP_CONVENTIONS_LINES = ("lld", "hld", "publish", "knowledge_base")
SETUP_FILE_KEYS = ("file:instructions",)
SETUP_MODEL_HINTS = ("instructions", "tools")
# `detect`: a built-in fact of the project (`project_name`: the folder's name; `dev_url`: the first address of the
# `## Deploy` section of conventions.md) — or the plugin's own rule list: [{"file": <path or [paths]>, "pattern":
# <regex, group 1 is the value> | "value": <the value when the file exists>}], the first hit wins; its last item may be
# a built-in fact name — the fallback when no file rule hits (it fills only an empty value, like the fact alone)
SETUP_DETECT = ("project_name", "dev_url")
SETUP_QUESTION_FIELDS = ("id", "type", "key", "keys", "default", "choices", "sets", "required", "when", "shared",
                         "advanced", "pattern", "min", "max", "suffix", "item", "empty", "recommend", "priority",
                         "from_map", "model", "detect", "normalize", "probe")
# `normalize`: the plugin's own rule for an address answer (`alespec_plugin_cli.normalize`), declared in its
# `setup.json` — so the framework knows no service: `rewrite` ([[regex, replacement], …] applied first), `require`
# (a regex the address must match; else the error is the plugin's `invalid_url` text), `keep` (what remains:
# `origin` = scheme://host[:port], with `path_until` the path before the first marker, unless the host matches
# `path_unless_host`; `url` = the address without query and fragment; `hostname` = the host only), `extract`
# ({question id: regex with one group, or `@scheme` / `@port` / `@path_until`} — further answers read from it)
NORMALIZE_FIELDS = ("rewrite", "require", "keep", "path_until", "path_unless_host", "extract", "locate")
NORMALIZE_KEEP = {"origin": ("url", "list"), "url": ("url", "list"), "hostname": ("string",)}
NORMALIZE_AT = ("@scheme", "@port", "@path_until")
SETUP_ID_RE = re.compile(r"^(@[a-z_]+|[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)?|conventions:[a-z_]+|file:[a-z_]+)$")
STATUSES = ("PASS", "SKIPPED", "FAIL_FIXABLE", "FAIL_FATAL")
ACTIONS = ("run", "teardown", "check")
PROJECT_DIR = ".alespec-plugins"
SRC_DIR = "src"              # .alespec-plugins/src/<code>/: the plugin code (installed by install-plugin)
INSTANCE_DIR = "instance"    # .alespec-plugins/instance/<NN>-<name>/: the instances (and groups.json)
# the folders of the platforms' files: the scripts run from `<project>/<one of these>/scripts/`
AGENT_BASES = (".claude", ".agents", ".codex", ".github", ".cursor")
CONFIG_NAME = "config.json"
RESULT_NAME = "result.json"
CODE_NAME_RE = re.compile(r"^[a-z][a-z0-9-]*$")
INSTANCE_RE = re.compile(r"^(\d{2})-([a-z][a-z0-9-]*)$")
INSTANCE_MAX = 40
DEFAULT_PRIORITY = 10
DEFAULT_TIMEOUT = 1800
SELFTEST_TIMEOUT = 120
FRAMEWORK_FIELDS = ("plugin", "enabled", "run", "teardown", "timeout", "on_fatal", "plugin_settings")
# `on_fatal`: what happens on a `FAIL_FATAL` at `validate_scan`: `stop` (default: validation stops) or
# `ask` (the phase asks the User: retry · continue without it · stop); it has no effect on other points
ON_FATAL = ("stop", "ask")
ON_FATAL_POINTS = ("validate_scan",)

# ── the point catalog ───────────────────────────────────────────────────────────
# (phase, point) in run order; the names are fixed: later rounds do not rename them, they only
# implement them. The diagram in `plugins.md` shows the same names.
POINTS = (
    ("brainstorm", "brainstorm_sources"),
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
    """An error in the code or the instance (the caller stops with `exit 2`)."""


# ── locations ───────────────────────────────────────────────────────────────────

def scripts_dir():
    """The scripts directory (where `alespec_plugin.py` lives; the plugin's `PYTHONPATH`)."""
    return _HERE


def code_root():
    """The plugin code: `.alespec-plugins/src/` of the project when installed (shared by every agent),
    `prompts/plugins/` in the source tree; `AS_PLUGIN_CODE_DIR` overrides it (tests)."""
    env = os.environ.get("AS_PLUGIN_CODE_DIR")
    if env:
        return Path(env)
    if _HERE.name == "scripts" and _HERE.parent.name in AGENT_BASES:
        return _HERE.parent.parent / PROJECT_DIR / SRC_DIR
    for d in (_HERE / "plugins", _HERE.parent / "plugins"):
        if d.is_dir():
            return d
    return _HERE / "plugins"


def instances_dir(root=None):
    """`.alespec-plugins/instance/`: the project's instances (and `groups.json`), shared by every agent."""
    return Path(root or project_root()) / PROJECT_DIR / INSTANCE_DIR


def legacy_layout(root=None):
    """The instance folders (and `groups.json`) still right under `.alespec-plugins/` — the old, shared layout.
    → [name]; [] if there is none."""
    base = Path(root or project_root()) / PROJECT_DIR
    if not base.is_dir():
        return []
    out = [d.name for d in sorted(base.iterdir()) if d.is_dir() and INSTANCE_RE.match(d.name)]
    if (base / GROUPS_NAME).is_file():
        out.append(GROUPS_NAME)
    return out


def legacy_message(root=None):
    """The error text of the old layout (None if the layout is right): what to run to move them."""
    names = legacy_layout(root)
    if not names:
        return None
    return ui("pl_legacy_layout", names=", ".join(names))


def project_root(start=None):
    """The project root: walking up from the working directory, the first directory that contains
    `conventions.md`, `.alespec-plugins/` or `.git`; failing that, the working directory."""
    here = Path(start or Path.cwd()).resolve()
    for d in (here, *here.parents):
        if (d / "conventions.md").is_file() or (d / PROJECT_DIR).is_dir() or (d / ".git").exists():
            return d
    return here


def framework_modules():
    """The framework's internal Python modules (the `.py` files in the scripts directory); of these,
    a plugin may import only `alespec_plugin`."""
    return {p.stem.replace("-", "_") for p in _HERE.glob("*.py")} - {"alespec_plugin"}


_CYCLE_RE = re.compile(r"cycle-0*(\d+(?:\.\d+)?)(?![\d.]\d)(_priority(?=_))?")


def cycle_token(*candidates):
    """`cycle-NN` from the first path/name that contains one; otherwise None. A prioritized
    cycle (`cycle-13_priority_x`) gives `cycle-13-priority`."""
    for c in candidates:
        if not c:
            continue
        m = _CYCLE_RE.search(str(c))
        if m:
            whole, _, sub = m.group(1).partition(".")
            return (f"cycle-{int(whole):02d}" + (f".{int(sub)}" if sub else "")
                    + ("-priority" if m.group(2) else ""))
    return None


# ── code ────────────────────────────────────────────────────────────────────────

class Code:
    """The code of an installed (or source-tree) plugin, validated."""

    def __init__(self, directory, manifest):
        self.dir = Path(directory)
        self.manifest = manifest
        self.name = manifest["name"]
        self.type = manifest["type"]
        self.version = str(manifest["version"])
        self.description = manifest["description"]
        # a few words for lists and menus (`summary`, optional); without it the description's first clause
        self.summary = (manifest.get("summary") or re.split(r"[:;.(]", self.description, 1)[0]).strip()
        self.defaults = manifest.get("defaults") or {}
        self.entry = self.dir / ENTRY[self.type]
        self.has_setup = (self.dir / SETUP_FILE).is_file()
        self.setup = None           # the `setup.json` (loaded by `validate_code`)

    def default_timeout(self):
        t = self.defaults.get("timeout")
        return t if isinstance(t, int) and t > 0 else DEFAULT_TIMEOUT

    def default_config(self):
        """The initial `config.json` of a new instance (for `/as-project-setup` and the self-test)."""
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
                "description": self.description, "summary": self.summary, "dir": self.dir.as_posix(),
                "setup": self.has_setup, "defaults": self.defaults}


def _bindings_problems(entries, where, kind):
    """(errors, warnings) for a `run` / `teardown` list."""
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
    """Validate the code: returns a `Code`, or raises `PluginError` naming the error. `setup=True` also checks
    the setup schema (the `validate` command, the installer, `./alespec plugin`); the run contract is just
    `plugin.json` and the entry point, so code without a schema still runs."""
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
    if "summary" in m and (not isinstance(m["summary"], str) or not m["summary"].strip()
                           or not m["summary"].isascii() or len(m["summary"]) > SUMMARY_MAX):
        raise PluginError(ui("pl_bad_summary", path=path.as_posix(), max=SUMMARY_MAX))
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
    """A plugin is entirely in English; its only language directory holds the setup texts:
    `lang/{hu,en}/setup.json`, and no other file may be in it."""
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
    """The texts of `lang/<lang>/setup.json` (a dict); falls back to English if the file is missing."""
    for code in (lang_code, "en"):
        path = Path(directory) / "lang" / (code or "en") / SETUP_FILE
        if path.is_file():
            return json.loads(path.read_text(encoding="utf-8"))
    return {}


def _regex_ok(value, groups=0):
    try:
        return isinstance(value, str) and re.compile(value).groups >= groups
    except re.error:
        return False


def _normalize_ok(q):
    """Whether a question's `normalize` rule is well-formed and fits its type."""
    rule = q["normalize"]
    if not isinstance(rule, dict) or set(rule) - set(NORMALIZE_FIELDS):
        return False
    types = NORMALIZE_KEEP.get(rule.get("keep", "url"))
    if not types or q["type"] not in types or (q["type"] == "list" and q.get("item") != "url"):
        return False
    rw = rule.get("rewrite", [])
    if not isinstance(rw, list) or not all(isinstance(x, list) and len(x) == 2 and _regex_ok(x[0])
                                           and isinstance(x[1], str) for x in rw):
        return False
    if "require" in rule and not _regex_ok(rule["require"]):
        return False
    if "path_unless_host" in rule and not _regex_ok(rule["path_unless_host"]):
        return False
    markers = rule.get("path_until", [])
    if not isinstance(markers, list) or not all(isinstance(m, str) and m.startswith("/") for m in markers):
        return False
    loc = rule.get("locate")
    if loc is not None and not (isinstance(loc, dict) and not set(loc) - {"path", "prefixes", "into", "scheme_into"}
                                and isinstance(loc.get("path"), str) and loc["path"].startswith("/")
                                and isinstance(loc.get("into"), str)
                                and isinstance(loc.get("prefixes", []), list)
                                and all(isinstance(p, str) and p for p in loc.get("prefixes", []))):
        return False
    extract = rule.get("extract", {})
    return isinstance(extract, dict) and all(
        isinstance(k, str) and (v in NORMALIZE_AT or _regex_ok(v, 1)) for k, v in extract.items())


def _detect_ok(rule):
    """`detect`: a built-in fact name, or a list of {"file", "pattern" | "value"} rules — the last item may be a
    built-in fact name (the fallback)."""
    if isinstance(rule, str):
        return rule in SETUP_DETECT
    if not isinstance(rule, list) or not rule:
        return False
    if isinstance(rule[-1], str):
        if rule[-1] not in SETUP_DETECT or len(rule) < 2:
            return False
        rule = rule[:-1]
    for r in rule:
        if not isinstance(r, dict) or set(r) - {"file", "pattern", "value"} or ("pattern" in r) == ("value" in r):
            return False
        files = r.get("file")
        files = files if isinstance(files, list) else [files]
        if not files or not all(isinstance(f, str) and f and not f.startswith("/") and ".." not in f for f in files):
            return False
        if "pattern" in r and not _regex_ok(r["pattern"], 1):
            return False
        if "value" in r and not isinstance(r["value"], str):
            return False
    return True


def validate_setup(directory, manifest):
    """Validate the setup question schema (`setup.json`) and its two language texts: returns the schema dict, or
    raises `PluginError`. The old interview (`setup_plugin.md`, no schema) is an error, with the fix."""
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
        if "normalize" in q and not _normalize_ok(q):
            raise _setup_error(path, f"{where}: normalize")
        # `probe`: false switches off the reachability probe of an address question (on by default)
        if "probe" in q and (not isinstance(q["probe"], bool)
                             or not (q["type"] == "url" or (q["type"] == "list" and q.get("item") == "url"))):
            raise _setup_error(path, f"{where}: probe")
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
                # a key without a default is allowed only on a required question (e.g. the `agent` type's `subagent`)
                raise _setup_error(path, f"{where}: {key} ∉ plugin_settings")
        for dep in (q.get("when") or {}):
            if dep not in known and dep not in settings and dep not in fan_keys and not dep.startswith("@"):
                raise _setup_error(path, f"{where}: when.{dep}")
        if q.get("model") and q["model"] not in SETUP_MODEL_HINTS:
            raise _setup_error(path, f"{where}: model")
        if q.get("detect") and not _detect_ok(q["detect"]):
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
    for q in questions:
        for other in ((q.get("normalize") or {}).get("extract") or {}):
            if other not in known:
                raise _setup_error(path, f"{q['id']}: normalize.extract.{other}")
    if any(q.get("key", q["id"]) == "file:instructions" for q in questions) \
            and not isinstance(data.get("instructions_template"), str):
        raise _setup_error(path, "instructions_template")
    # the plugin's prerequisite check: run after these questions (`./alespec plugin setup`), so the file must exist
    prereq_after = data.get("prereq_after")
    if prereq_after is not None:
        if not isinstance(prereq_after, list) or any(h not in known for h in prereq_after):
            raise _setup_error(path, "prereq_after")
        if not (directory / "prereq.py").is_file():
            raise _setup_error(path, "prereq_after: prereq.py")
    # the two language texts: every question needs a label, every choice a caption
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
        if any((q.get("normalize") or {}).get("require") for q in questions) \
                and not (isinstance(text.get("invalid_url"), str) and "{value}" in text["invalid_url"]):
            raise _setup_error(tpath, "invalid_url ({value})")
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
    """[(file, line, module)]: imports of the framework's internal modules in the plugin's `.py` files."""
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
    """{name: Code or PluginError}: the plugin codes in the running platform's plugin directory."""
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


# ── instances ───────────────────────────────────────────────────────────────────

class Instance:
    """One instance (`.alespec-plugins/instance/<NN>-<name>/`): its config, code, errors and warnings.
    A faulty instance is `FAIL_FATAL` on every point."""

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
    where = (Path(PROJECT_DIR) / inst.dir.parent.name / inst.name / CONFIG_NAME).as_posix()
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
    try:                    # the instance's own `conventions.md` lines (`to-conventions.json`), when it has any
        __import__("plugin_conventions").read(inst.dir)
    except ValueError as e:
        inst.errors.append(str(e))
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
    """The project's instances (`instances_dir`), ordered by directory name."""
    base = instances_dir(root)
    if not base.is_dir():
        return []
    return [load_instance(d, codes_root) for d in sorted(p for p in base.iterdir() if p.is_dir()
                                                         and not p.name.startswith("."))]


def bound(insts, point, kind="run"):
    """The enabled instances bound to the point, in run order: by `priority`, then by name."""
    out = [i for i in insts if i.enabled and point in i.points(kind)]
    return sorted(out, key=lambda i: (i.priority(point, kind), i.name))


# ── checking the response ───────────────────────────────────────────────────────

def _inside(path, folder):
    try:
        Path(path).resolve().relative_to(Path(folder).resolve())
        return True
    except ValueError:
        return False


def check_result(path, out_dir):
    """(data, error): `result.json` checked against the contract (`plugin-result.schema.json`); the
    error text names the problem (an invalid response is `FAIL_FATAL`)."""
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
    """A `FAIL_FATAL` response produced by the framework (the plugin did not run, or returned an
    invalid response)."""
    out = {"contract": CONTRACT, "status": "FAIL_FATAL", "message": message, "items": [], "reports": []}
    if instructions:
        out["instructions"] = instructions
    return out


GROUPS_NAME = "groups.json"


def groups_path(root=None):
    return instances_dir(root) / GROUPS_NAME


def read_groups(root=None):
    """The groups in `.alespec-plugins/instance/groups.json`: instances created together by one setup (fan-out), as
    `[{"id", "code", "choice", "instances": [...]}]`. A missing or unreadable file gives [] (the doctor reports it)."""
    path = groups_path(root)
    if not path.is_file():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError:
        return []
    groups = data.get("groups") if isinstance(data, dict) else None
    if not isinstance(groups, list):
        return []
    return [g for g in groups if isinstance(g, dict) and isinstance(g.get("id"), str)
            and isinstance(g.get("instances"), list) and all(isinstance(n, str) for n in g["instances"])]


def write_groups(root, groups):
    """Write the groups back; a group left with fewer than two members is dropped, and so is the file when empty."""
    groups = [g for g in groups if len(g.get("instances") or []) > 1]
    path = groups_path(root)
    if not groups:
        if path.is_file():
            path.unlink()
        return
    write_json(path, {"groups": groups})


def group_of(root, name):
    """The instance's group (a dict), or None."""
    return next((g for g in read_groups(root) if name in g["instances"]), None)


def group_problems(root=None):
    """Problems in `groups.json`: unreadable; nonexistent instance; one instance in two groups; an instance
    of a different code in the group. Returns [text]."""
    path = groups_path(root)
    if not path.is_file():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("groups"), list):
            raise ValueError("groups")
    except ValueError:
        return [ui("pl_groups_unreadable", path=f"{PROJECT_DIR}/{INSTANCE_DIR}/{GROUPS_NAME}")]
    out, seen = [], {}
    base = instances_dir(root)
    for g in read_groups(root):
        for n in g["instances"]:
            cfg = base / n / CONFIG_NAME
            if not cfg.is_file():
                out.append(ui("pl_groups_missing", group=g["id"], name=n))
                continue
            try:
                code = json.loads(cfg.read_text(encoding="utf-8")).get("plugin")
            except ValueError:
                code = None
            if g.get("code") and code and code != g["code"]:
                out.append(ui("pl_groups_code", group=g["id"], name=n, code=code, want=g["code"]))
            if n in seen:
                out.append(ui("pl_groups_twice", name=n, groups=f"{seen[n]}, {g['id']}"))
            seen.setdefault(n, g["id"])
    return out


def write_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# ── running a `command` ─────────────────────────────────────────────────────────

def plugin_env(input_path):
    env = dict(os.environ)
    env["AS_INPUT"] = Path(input_path).resolve().as_posix()
    env["PYTHONPATH"] = scripts_dir().as_posix() + (os.pathsep + env["PYTHONPATH"]
                                                    if env.get("PYTHONPATH") else "")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env.setdefault("PYTHONIOENCODING", "utf-8")
    return env


def run_command(code, input_path, cwd, timeout):
    """Run `run.py` with the same Python. Returns (exit code, or None on timeout; output)."""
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


# ── self-test ───────────────────────────────────────────────────────────────────

def selftest(directory):
    """(ok?, line): `action: check` with the `defaults`, in a temporary project. The code fails on:
    invalid response, crash, timeout, internal import, old contract.
    An environment-caused `FAIL_FATAL` is not a failure; the line is then a warning with the `instructions`.
    The `mcp` and `agent` types have no runtime self-test (a script cannot call them): their shape is the check."""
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
            # the problem is the configuration (the `defaults` role is not set yet, which is normal for a multi-role
            # code), not the machine: the instance provides it (live test: "would not run on this machine" at
            # install time alarmed users)
            return True, ui("pl_selftest_config", name=code.name, message=res["message"])
        if res["status"] == "FAIL_FATAL":
            return True, ui("pl_selftest_env", name=code.name, message=res["message"],
                            instructions=res.get("instructions") or "—")
        return True, ui("pl_selftest_ok", name=code.name, status=res["status"], message=res["message"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ── the plugin tree ─────────────────────────────────────────────────────────────

# The table's own labels, in the project's language (`pl_col_*`, `pl_tree_*`).
def _label(key):
    return ui({"instances": "pl_tree_instances", "codes": "pl_tree_codes"}.get(key, f"pl_col_{key}"))


def _color_on():
    return sys.stdout.isatty() and not os.environ.get("NO_COLOR")


def _paint(text, code):
    return f"\033[{code}m{text}\033[0m" if code and _color_on() else text


def _vlen(text):
    return len(re.sub(r"\033\[[0-9;]*m", "", text))


def _table(headers, rows):
    """A boxed table: `rows` are lists of (text, color code or None), or `None` for a horizontal separator line;
    the width is measured on the plain text, so the colors do not break the alignment."""
    cells = [[(h, "1")] for h in headers]
    widths = [max([_vlen(h)] + [_vlen(r[n][0]) for r in rows if r is not None]) for n, h in enumerate(headers)]
    dim = "2"

    def line(left, mid, right):
        return _paint(left + mid.join("─" * (w + 2) for w in widths) + right, dim)

    def row(values):
        bar = _paint("│", dim)
        return bar + bar.join(" " + _paint(t, c) + " " * (widths[n] - _vlen(t)) + " "
                              for n, (t, c) in enumerate(values)) + bar
    out = [line("┌", "┬", "┐"), row([c[0] for c in cells]), line("├", "┼", "┤")]
    out += [line("├", "┼", "┤") if r is None else row(r) for r in rows]
    out.append(line("└", "┴", "┘"))
    return out


def tree(root=None, codes_root=None):
    """The plugin tree as tables: the instances by phase -> anchor in run order (with their code, type and
    state), the unbound ones, the groups, the installed codes with their instance count; then the faults and
    the "more factory plugins" block. Colored on a terminal (not with `NO_COLOR`)."""
    insts = instances(root, codes_root)
    codes = installed_codes(codes_root)
    lines = []
    GREEN, YELLOW, RED, CYAN, DIM, BOLD = "32", "33", "31", "36", "2", "1"

    def state(i):
        if i.errors:
            return (ui("pl_tree_error"), RED)
        if not i.enabled:
            return (ui("pl_tree_disabled"), YELLOW)
        return (ui("pl_tree_enabled"), GREEN)

    def inst_cells(i):
        return [(i.name, BOLD), (i.code_name or "?", CYAN), (i.type or "?", None), state(i)]

    rows = []
    for phase in dict.fromkeys(ph for ph, _ in POINTS):
        first_phase = True
        for p in [p for ph, p in POINTS if ph == phase]:
            run = sorted([i for i in insts if p in i.points("run")], key=lambda i: (i.priority(p), i.name))
            td = sorted([i for i in insts if p in i.points("teardown")],
                        key=lambda i: (i.priority(p, "teardown"), i.name))
            first_point = True
            for order, i in [(str(n), i) for n, i in enumerate(run, 1)] + [("teardown", i) for i in td]:
                if first_phase and rows:
                    rows.append(None)                  # a line between the phases
                rows.append([(phase.upper() if first_phase else "", BOLD), (p if first_point else "", None),
                             (order, DIM)] + inst_cells(i))
                first_phase = first_point = False
    for i in insts:
        for k in ("run", "teardown"):
            for p in i.points(k):
                if p not in POINT_NAMES:
                    if rows and rows[-1] is not None and rows[-1][0][0] != "?":
                        rows.append(None)
                    near = difflib.get_close_matches(p, POINT_NAMES, n=1)
                    rows.append([("?", RED), (p + (f" ({near[0]}?)" if near else ""), RED),
                                 (ui("pl_tree_bad_point"), RED)] + inst_cells(i))
    for i in insts:
        if not i.points("run") and not i.points("teardown"):
            if rows and rows[-1] is not None and rows[-1][0][0] != ui("pl_tree_unbound"):
                rows.append(None)
            rows.append([(ui("pl_tree_unbound"), YELLOW), ("—", DIM), ("", None)] + inst_cells(i))
    if rows:
        lines.append(_paint(_label("instances"), BOLD))
        lines += _table([_label("phase"), _label("anchor"), "#", _label("instance"),
                         _label("code"), _label("type"), _label("state")], rows)
    groups = read_groups(root)
    if groups:
        lines.append("")
        lines.append(_paint(ui("pl_tree_groups"), BOLD))
        for g in groups:
            lines.append(f"  {g['id']} ({g.get('code') or '?'}" + (f", {g['choice']}" if g.get("choice") else "")
                         + "): " + ", ".join(g["instances"]))
    if codes:
        count = {}
        for i in insts:
            count[i.code_name] = count.get(i.code_name, 0) + 1
        crow = []
        for n, c in codes.items():
            if isinstance(c, PluginError):
                crow.append([(n, BOLD), ("?", None), ("?", None), ("✗ " + str(c).splitlines()[0], RED)])
            else:
                k = count.get(n, 0)
                crow.append([(n, CYAN), (c.type, None), (c.version, None),
                             (str(k), GREEN) if k else (ui("pl_tree_no_instance"), DIM)])
        lines.append("")
        lines.append(_paint(_label("codes"), BOLD))
        lines += _table([_label("code"), _label("type"), _label("version"), _label("count")], crow)
    problems = [_paint(f"⚠ {pr}", YELLOW) for pr in group_problems(root)]
    legacy = legacy_message(root)
    if legacy:
        problems.insert(0, _paint(f"✗ {legacy}", RED))
    for i in insts:
        problems += [_paint(f"✗ {i.name}: {e}", RED) for e in i.errors]
        problems += [_paint(f"⚠ {i.name}: {w}", YELLOW) for w in i.warnings]
    if problems:
        lines.append("")
        lines += problems
    if not insts and not codes:
        lines.append(ui("pl_tree_empty"))
    # The framework's other built-in plugins: the project sees only the installed codes; the rest are
    # listed and installed by `install-plugin` in the framework repo (the steps spelled out verbatim).
    proj = Path(root).resolve() if root else Path.cwd()
    from lang_keys import commands
    lines.append("")
    lines.append(_paint(commands(ui("pl_tree_more", path=proj.as_posix())), DIM))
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
    d = instances_dir(root) / args.name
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
