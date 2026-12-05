#!/usr/bin/env python3
"""alespec_plugin — the public helper module for ale-spec plugins (contract 1).

A plugin is a black box with one entry point. The framework writes an `input.json`, runs the
plugin, and reads the plugin's answer, `<out_dir>/result.json`. A `command` plugin's
`run.py` may import **only this module** from the framework (the installer rejects any other
framework import); everything here uses the Python standard library (3.9+).

Typical `run.py`:

    import alespec_plugin as ap

    ctx = ap.context()                       # reads input.json (AS_INPUT)
    if ctx.action == "check":
        ...                                  # look at settings and the environment
        ctx.finish(ap.PASS, "settings look fine")
    s = ctx.settings()                       # config.json plugin_settings + plugin.json defaults
    token = ctx.secret(s["token_env"])       # env -> .alespec-secrets/ -> .alespec-env/
    ...
    ctx.finish(ap.FAIL_FIXABLE, "2 findings",
               items=[{"id": "rule-x:src/a.py", "text": "..."}],
               reports=["report.md"])        # relative to out_dir

The answer (`result.json`):
    contract       1
    status         PASS | SKIPPED | FAIL_FIXABLE | FAIL_FATAL
    message        one sentence, always
    items          [{id, text}] — only with FAIL_*; at least one with FAIL_FIXABLE
    reports        [paths relative to out_dir] — optional
    instructions   free text for the agent that continues at the anchor — optional

`finish()` masks every secret value read through `secret()` in the message, the items,
the instructions and the files listed in `reports`.
"""

import json
import os
import re
import sys
from pathlib import Path

CONTRACT = 1
PASS, SKIPPED, FAIL_FIXABLE, FAIL_FATAL = "PASS", "SKIPPED", "FAIL_FIXABLE", "FAIL_FATAL"
STATUSES = (PASS, SKIPPED, FAIL_FIXABLE, FAIL_FATAL)
ACTIONS = ("run", "teardown", "check")
PLUGINS_DIR = ".alespec-plugins"
SECRETS_DIR = ".alespec-secrets"
ENV_DIR = ".alespec-env"
CONFIG_NAME = "config.json"
RESULT_NAME = "result.json"
MASK = "***"


class PluginInputError(Exception):
    """The input is missing or malformed (the framework's fault, not the plugin's)."""


def _read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _env_file(folder):
    """[(name, value)] from every `NAME=value` line of the files in a settings folder."""
    out = []
    if not folder.is_dir():
        return out
    for f in sorted(p for p in folder.iterdir() if p.is_file() and not p.name.startswith(".")
                    and p.name.lower() not in ("readme.md", ".gitignore")):
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        for line in lines:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            if line.startswith("export "):
                line = line[7:].strip()
            name, _, value = line.partition("=")
            name, value = name.strip(), value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
                value = value[1:-1]
            if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
                out.append((name, value))
    return out


def in_ci():
    """True on a CI runner (`CI=true` or the framework's `AS_CI_RUN=1`) — but not in the PR round
    run on the developer's machine (`ci-run-review-merge.sh --local` sets `AS_CI_LOCAL=1`)."""
    if os.environ.get("AS_CI_LOCAL") == "1":
        return False
    return (os.environ.get("CI", "").strip().lower() in ("1", "true", "yes")
            or os.environ.get("AS_CI_RUN") == "1")


class Context:
    """One plugin call: the input, the paths, the settings, the secrets, and the answer."""

    def __init__(self, data, input_path=None):
        if not isinstance(data, dict):
            raise PluginInputError("input.json is not an object")
        self.data = data
        self.input_path = Path(input_path) if input_path else None
        self.contract = data.get("contract")
        plugin = data.get("plugin") or {}
        self.instance = plugin.get("name") or ""
        self.code = plugin.get("code") or ""
        self.type = plugin.get("type") or ""
        self.version = plugin.get("version") or ""
        self.action = data.get("action") or "run"
        if self.action not in ACTIONS:
            raise PluginInputError(f"unknown action: {self.action!r}")
        self.point = data.get("point") or {}
        self.cycle = data.get("cycle") or {}
        root = data.get("project_root")
        if not root:
            raise PluginInputError("input.json has no project_root")
        self.project_root = Path(root)
        rel = data.get("out_dir")
        if not rel:
            raise PluginInputError("input.json has no out_dir")
        self.out_dir_rel = rel
        self.out_dir = (self.project_root / rel)
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.config_path = self.project_root / PLUGINS_DIR / self.instance / CONFIG_NAME \
            if self.instance else None
        self.code_dir = Path(data["code_dir"]) if data.get("code_dir") else None
        self._secrets = set()

    # ── settings ──────────────────────────────────────────────────────────────

    def defaults(self):
        """`defaults.plugin_settings` of the plugin's `plugin.json` ({} if none)."""
        if not self.code_dir:
            return {}
        try:
            manifest = _read_json(self.code_dir / "plugin.json")
        except (OSError, ValueError):
            return {}
        return dict(((manifest.get("defaults") or {}).get("plugin_settings")) or {})

    def config(self):
        """The instance's `config.json` ({} if missing; the self-test runs without one)."""
        if self.data.get("config") is not None:
            return dict(self.data["config"])
        if self.config_path and self.config_path.is_file():
            try:
                return _read_json(self.config_path)
            except (OSError, ValueError):
                return {}
        return {}

    def settings(self):
        """The instance's `plugin_settings`; a key missing from the config comes from
        `plugin.json` `defaults.plugin_settings` (the config file is never written)."""
        out = self.defaults()
        out.update(self.config().get("plugin_settings") or {})
        return out

    def instance_number(self):
        """The `NN` of the `<NN>-<name>` instance name, or None."""
        m = re.match(r"^(\d{2})-", self.instance or "")
        return m.group(1) if m else None

    # ── secrets ───────────────────────────────────────────────────────────────

    def secret(self, name):
        """A secret's value by its variable name: the environment, then `.alespec-secrets/`,
        then `.alespec-env/`; None when unset. Every value read here is masked in the answer."""
        if not name:
            return None
        value = os.environ.get(name)
        if not value:
            for folder in (SECRETS_DIR, ENV_DIR):
                for n, v in _env_file(self.project_root / folder):
                    if n == name and v:    # az üres sor (`NAME=`) nem érték
                        value = v
                        break
                if value:
                    break
        if value:
            self._secrets.add(value)
        return value or None

    def has_secret(self, name):
        """True when the named secret is set (the value is not returned)."""
        return self.secret(name) is not None

    def mask(self, text):
        """The text with every secret value read so far replaced by `***`."""
        if text is None:
            return text
        text = str(text)
        for value in sorted(self._secrets, key=len, reverse=True):
            if len(value) >= 4:
                text = text.replace(value, MASK)
        return text

    # ── paths ─────────────────────────────────────────────────────────────────

    def path(self, rel):
        """A project-relative path as an absolute Path."""
        return self.project_root / rel

    def out(self, name):
        """A file inside `out_dir`."""
        return self.out_dir / name

    # ── the answer ────────────────────────────────────────────────────────────

    def result(self, status, message, items=(), reports=(), instructions=None, warnings=()):
        """The answer as a dict (masked). `warnings`: optional texts the runner prints as
        `⚠ <instance>: <text>` lines with any status, and the phase carries into its closing message."""
        if status not in STATUSES:
            raise ValueError(f"unknown status: {status!r}")
        data = {"contract": CONTRACT, "status": status, "message": self.mask(message)}
        items = [{"id": str(i["id"]), "text": self.mask(i["text"])} for i in (items or [])]
        if items:
            data["items"] = items
        if reports:
            data["reports"] = [str(r) for r in reports]
        if instructions:
            data["instructions"] = self.mask(instructions)
        warnings = [self.mask(w) for w in (warnings or ()) if str(w).strip()]
        if warnings:
            data["warnings"] = warnings
        return data

    def finish(self, status, message, items=(), reports=(), instructions=None, code=0, warnings=()):
        """Write `<out_dir>/result.json` (masked) and exit."""
        data = self.result(status, message, items, reports, instructions, warnings)
        for rel in data.get("reports", []):
            p = self.out_dir / rel
            if p.is_file() and self._secrets:
                try:
                    p.write_text(self.mask(p.read_text(encoding="utf-8")), encoding="utf-8")
                except (OSError, UnicodeDecodeError):
                    pass
        (self.out_dir / RESULT_NAME).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                                                encoding="utf-8")
        sys.exit(code)


def context(path=None):
    """The current call's context; the input path comes from `AS_INPUT` (or the argument)."""
    path = path or os.environ.get("AS_INPUT")
    if not path:
        raise PluginInputError("AS_INPUT is not set — the plugin must be started by the framework")
    try:
        data = _read_json(path)
    except (OSError, ValueError) as e:
        raise PluginInputError(f"cannot read input.json: {e}")
    return Context(data, path)
