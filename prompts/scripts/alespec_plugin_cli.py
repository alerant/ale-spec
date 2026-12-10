#!/usr/bin/env python3
"""`./alespec plugin …` — commands for plugin instances (loaded by `alespec_cli.py`).

The plugin code (`<platform>/scripts/plugins/<code>/`) is installed by `install-plugin`; this module creates and
changes the project's instances (`.alespec-plugins/instance/<NN>-<name>/config.json`) according to the question schema
in the code's `setup.json`:

    ./alespec plugin list [--json]                   the tree: phase → point → instances (`plugin_loader.py list`)
    ./alespec plugin schema <code> [--json]          the setup questions (for an agent: build the answers file)
    ./alespec plugin setup <code> [--name <name>]    a new instance (or several, if the schema fans out)
    ./alespec plugin update <instance> [--group]     the parameters of an existing instance (or of its group)
    ./alespec plugin check <instance> [--group] | --all   test the instance (`plugin-run.py --check`)
    ./alespec plugin enable | disable <instance> [--group]   turn on and off
    ./alespec plugin rename <instance> <new-name>    rename (the sequence number stays)
    ./alespec plugin unset <instance> [--group]      take the instance off after confirmation (the code stays); lists orphaned secret names

The instances one setup created together (a fan-out) are a group in `.alespec-plugins/instance/groups.json`
(`plugin_loader.read_groups`): `--group` acts on all members, the shared questions asked once.

Answers: on a TTY it asks; non-interactively via `--answers <file.json>`, `--set key=value` (repeatable),
`--yes` (default value for unanswered questions; confirms deletion). At the end of `setup` and `update`, on a
terminal it asks for the values of secrets that are still empty (visible input — the user's request; Enter:
later) and writes them to a file in `.alespec-secrets/` — it never prints them; then `check` runs and also
tests the connection (`--no-check`: skip it). Only the variable name goes into the config
(`<IDENTIFIER>_<SUFFIX>`); non-interactively it does not ask for secrets, and `check` writes the empty line
into `.alespec-secrets/local.env`.

A service URL can be pasted from any of its pages: following the schema's `normalize` rule (declared by the
plugin in its `setup.json`) the command takes the root from it, and also suggests whatever else can be read
from it (the project key, its ID, the scheme, the port) (`normalize`).

The answers file (JSON):

    {"identifier": "ATLASSIAN", "role": "follow", "base_url": "https://example.atlassian.net",
     "instances": {"jira-move": {"transition_map.after_create_pr": "In Review"}}}

the keys are the schema's question IDs (including the fan-out's); `identifier` is the identifier used in
secret names; under `instances`, each instance (by its name in the schema) has its own answers.

Exit code: 0 done (`check` is green) · 1 the instance was created, `check` reports something to do · 2 invalid
call or answer — in that case nothing is written.
"""

import argparse
import difflib
import json
import os
import re
import shutil
import sys
from pathlib import Path

import agent_call
import alespec_cli as cli
import plugin_loader as pl
from doc_parsers import CONVENTIONS_FORMAT, SETUP_PLUGINS_ONLY
from lang_keys import command_prefix, fld, lang, sec, ui

CONVENTIONS = "conventions.md"
INSTRUCTIONS = "instructions.md"
IDENT_RE = re.compile(r"^[A-Z][A-Z0-9_]*$")
YES = ("y", "yes", "i", "igen", "true", "1")
NO = ("n", "no", "nem", "false", "0")
EMPTY_WORDS = ("-", "—")
CONV_LINE_KEYS = {"lld": "plc_line_lld", "hld": "plc_line_hld", "knowledge_base": "plc_line_knowledge_base",
                  "publish": "plc_line_publish"}
SETUP_STATE_NOTE = ("_The project setup is not finished: only the plugin instances and their own lines are here. "
                    "The cycles cannot start; continue with `{cmd}`._")


KEEP = object()     # `update`: keep the existing `instructions.md`


# Tasks for the model — the output is always a JSON file (`{out}`), which the engine validates.
M8_PROMPT = """You write the task of an ale-spec plugin instance (plugin `{code}`, instance `{name}`).
The developer described it in their own words (any language):

{sentences}

Rewrite it as the "Task" part of the instance's instructions: plain English, 1-6 sentences, imperative and
concrete (what to check or do, and what counts as a problem). No headings, no Markdown fences, no placeholders.
Write JSON into the file {out}: {{"task": "<the English task text>"}}"""

M9_PROMPT = """List the tools that the MCP server `{server}` offers in THIS session: look at your own tool list,
do not call any tool. The name may carry the client's own prefix: if no server is named exactly `{server}`, the one
whose name ends with it (case ignored — e.g. the connector `claude.ai Atlassian` for `atlassian`) is the server.
List ONLY the tools that fit this purpose: {purpose}
Prefer read-only tools; never a tool that writes, edits or deletes unless the purpose asks for it.
Write JSON into the file {out}:
{{"server_visible": true, "tools": ["<tool name as the server names it, without the client's prefix>", ...]}}
If you see no such MCP server, write {{"server_visible": false, "tools": []}}."""

M10_PROMPT = """You fill in the setup answers of the ale-spec plugin `{code}` from the developer's request (any language):

{request}

The questions (JSON; `choices` are the only valid values of an enum; `points` takes a list of anchor names):
{questions}

Answer only what the request says or clearly implies; leave every other question out. Never put a secret value
anywhere (a secret is referred to by its variable name only).
Write JSON into the file {out}: {{"answers": {{"<question id>": <value>, ...}}}}"""


class Stop(Exception):
    """Invalid call or answer: the message goes to stderr, `exit 2`, nothing is written."""


def _root():
    return cli.project_root()


def _plugins_dir(root=None):
    """The instance folder: `.alespec-plugins/instance/`."""
    return pl.instances_dir(root or _root())


def _empty(v):
    if v is KEEP:
        return False
    return v is None or v == "" or v == [] or v == {}


def _show(v):
    if v is KEEP:
        return ui("plc_keep")
    if isinstance(v, bool):
        return ui("plc_yes") if v else ui("plc_no")
    if isinstance(v, list):
        return ", ".join(str(x) for x in v)
    return "" if v is None else str(v)


def _install_cmd(code, root):
    if os.name == "nt" and not os.environ.get("MSYSTEM"):
        return f".\\install-plugin.ps1 {code} --path {root}"
    return f"./install-plugin.sh {code} --path {root}"


def _tty():
    return sys.stdin.isatty() and sys.stdout.isatty()


# ── answers ─────────────────────────────────────────────────────────────────────

class Answers:
    """Non-interactive answers: the file (`--answers`), the `--set` pairs, and `--yes`."""

    def __init__(self, path=None, sets=(), yes=False):
        self.top, self.per, self.identifier = {}, {}, None
        self.yes = yes
        self.given = False
        if path:
            p = cli.caller_path(path)
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, ValueError) as e:
                raise Stop(ui("plc_answers_bad", path=p, err=e))
            if not isinstance(data, dict):
                raise Stop(ui("plc_answers_bad", path=p, err="{…}"))
            data = dict(data)
            self.identifier = data.pop("identifier", None)
            per = data.pop("instances", {}) or {}
            if not isinstance(per, dict) or any(not isinstance(v, dict) for v in per.values()):
                raise Stop(ui("plc_answers_bad", path=p, err="instances"))
            self.top, self.per = data, per
            self.given = True
        for pair in sets or ():
            if "=" not in pair:
                raise Stop(ui("plc_set_bad", pair=pair))
            k, v = pair.split("=", 1)
            k = k.strip()
            value = v       # text; converting it by type is up to the question (`parse_value`)
            if v.strip()[:1] == "[":
                try:
                    value = json.loads(v)
                except ValueError:
                    pass
            if k == "identifier":
                self.identifier = value
            else:
                self.top[k] = value
            self.given = True

    def get(self, qid, spec=None):
        if spec and qid in self.per.get(spec, {}):
            return True, self.per[spec][qid]
        if qid in self.top:
            return True, self.top[qid]
        return False, None

    def check_keys(self, allowed, specs):
        bad = [k for k in self.top if k not in allowed]
        for name, values in self.per.items():
            if name not in specs:
                bad.append(f"instances.{name}")
            bad += [f"instances.{name}.{k}" for k in values if k not in allowed]
        if bad:
            raise Stop(ui("plc_answers_unknown", keys=", ".join(bad), valid=", ".join(sorted(allowed))))


# ── value validation ────────────────────────────────────────────────────────────

# further answers read from a normalized URL, keyed by question ID ({question: {other question: value}});
# `interview` takes them out (`_apply_extras`)
URL_EXTRAS = {}


def _cut(path, markers):
    path = path + "/"
    cut = min((path.find(m) for m in markers if path.find(m) >= 0), default=-1)
    return (path[:cut] if cut >= 0 else path).rstrip("/")


def probe_url(url, timeout=6):
    """Whether an address answers: ("ok" | "warn" | "down", detail), or None when probing is off
    (`ALESPEC_NO_URL_PROBE=1`). No credentials are sent: a login wall (401 / 403) or a hidden page (404) is a
    warning only — the instance's `check` reads the address with its secret at the end."""
    if os.environ.get("ALESPEC_NO_URL_PROBE"):
        return None
    import urllib.error
    import urllib.request
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": "ale-spec-setup"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return "ok", f"HTTP {resp.status}"
        except urllib.error.HTTPError as e:
            if e.code in (405, 501) and method == "HEAD":
                continue
            if e.code in (401, 403, 404):
                return "warn", f"HTTP {e.code}"
            return ("warn" if e.code < 500 else "down"), f"HTTP {e.code}"
        except (urllib.error.URLError, OSError, ValueError) as e:
            return "down", str(getattr(e, "reason", e))
    return "down", "?"


def _probe_ok(q, url):
    """Probe one address on a terminal and say what came back; an unreachable one is kept only on request.
    A question switches it off with `"probe": false` in the plugin's `setup.json`."""
    if q.get("probe") is False:
        return True
    got = probe_url(url)
    if got is None:
        return True
    state, detail = got
    if state == "ok":
        print("    ✓ " + ui("plc_probe_ok", detail=detail))
        return True
    if state == "warn":
        print("    ⚠ " + ui("plc_probe_warn", detail=detail))
        return True
    print("    ✗ " + ui("plc_probe_down", url=url, detail=detail))
    try:
        raw = input("    " + ui("plc_probe_keep") + " ").strip().lower()
    except EOFError:
        raw = ""
    return raw in YES


def _answers_at(url, timeout=5):
    """Whether `url` answers 2xx to a plain GET (no credentials) — the probe of the `locate` rule."""
    import urllib.request
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "ale-spec-setup"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return 200 <= resp.status < 300
    except Exception:  # noqa: BLE001 — any failure means "not here"
        return False


def _locate(rule, schemes, netloc, before, extras):
    """The `locate` rule of a `normalize` (`{"path", "prefixes", "into", "scheme_into"}`): when the address's own
    path prefix is empty and the service does not answer at `<scheme>://<netloc><path>`, the usual prefixes are
    tried; the first one that answers goes into the `into` question (and the scheme that answered into
    `scheme_into`). Off with `ALESPEC_NO_URL_PROBE=1`."""
    if os.environ.get("ALESPEC_NO_URL_PROBE") or before:
        return
    for scheme in schemes:
        base = f"{scheme}://{netloc}"
        found = None
        if _answers_at(base + rule["path"]):
            found = ""
        else:
            for p in rule.get("prefixes") or []:
                if _answers_at(f"{base}/{p.strip('/')}{rule['path']}"):
                    found = "/" + p.strip("/")
                    break
        if found == "" and scheme == schemes[0]:
            return                          # where it was expected anyway: nothing to change, nothing to say
        if found is not None:
            extras[rule["into"]] = found
            if rule.get("scheme_into"):
                extras[rule["scheme_into"]] = scheme
            print("  " + ui("plc_located", url=base + found))
            return


def normalize(q, value):
    """(the rewritten value, {other question: value}) by the question's `normalize` rule — declared by the plugin
    in its `setup.json` (`plugin_loader.NORMALIZE_FIELDS`): the root from the address of any page of a service,
    and what else can be read from it (a project key, an ID, the scheme, the port). An address the rule's
    `require` refuses is a `ValueError` with the plugin's own `invalid_url` text."""
    from urllib.parse import unquote, urlsplit
    rule = q.get("normalize")
    if isinstance(rule, dict) and rule.get("locate") and rule.get("keep") == "hostname" and value \
            and re.match(r"^[A-Za-z0-9.-]+(:[0-9]{1,5})?$", value.strip()):
        extras = {}                         # a bare host: the scheme and the prefix are found by probing
        _locate(rule["locate"], ("https", "http"), value.strip(), "", extras)
        return value.strip().split(":")[0], extras
    if not isinstance(rule, dict) or not value or not re.match(r"^https?://\S+$", value):
        return value, {}
    url = value.strip()
    for pattern, replacement in rule.get("rewrite") or []:
        url = re.sub(pattern, replacement, url)
    if rule.get("require") and not re.match(rule["require"], url):
        raise ValueError((rule.get("_invalid") or ui("plc_bad_url", value="{value}")).replace("{value}", value))
    u = urlsplit(url)
    markers = rule.get("path_until") or []
    before = _cut(u.path, markers) if markers else u.path.rstrip("/")
    keep = rule.get("keep", "url")
    if keep == "origin":
        out = f"{u.scheme}://{u.netloc}"
        unless = rule.get("path_unless_host")
        if markers and not (unless and re.search(unless, u.hostname or "")):
            out += before
    elif keep == "hostname":
        out = u.hostname or value
    else:
        out = url.split("?", 1)[0].split("#", 1)[0].rstrip("/")
    extras = {}
    for other, how in (rule.get("extract") or {}).items():
        if how == "@scheme":
            extras[other] = u.scheme
        elif how == "@port":
            extras[other] = str(u.port or "")
        elif how == "@path_until":
            extras[other] = before
        else:
            m = re.search(how, url)
            if m:
                extras[other] = unquote(m.group(1))
    if rule.get("locate"):
        _locate(rule["locate"], (u.scheme,), u.netloc, before, extras)
    return out, extras


def parse_value(q, raw):
    """The answer converted by the question's type (the value), or `ValueError` with the reason."""
    kind = q["type"]
    if isinstance(raw, str):
        raw = raw.strip()
        if raw in EMPTY_WORDS:
            raw = ""
    if kind in ("list", "points"):
        if isinstance(raw, str):
            # a list of addresses may also be separated by spaces or line breaks (pasted from anywhere)
            sep = r"[,\s]+" if q.get("item") == "url" else ","
            items = [x.strip() for x in re.split(sep, raw)]
        elif isinstance(raw, list):
            items = [str(x).strip() for x in raw]
        else:
            raise ValueError(ui("plc_bad_list"))
        items = [x for x in items if x]
        if kind == "points":
            for p in items:
                if p not in pl.POINT_NAMES:
                    near = difflib.get_close_matches(p, pl.POINT_NAMES, n=1)
                    raise ValueError(ui("plc_bad_point", point=p, hint=(ui("pl_point_hint", name=near[0]) if near else "")))
        elif q.get("item") == "url":
            for x in items:
                if not re.match(r"^https?://\S+$", x):
                    raise ValueError(ui("plc_bad_url", value=x))
            if q.get("normalize"):
                fixed = [normalize(q, x)[0] for x in items]
                for given, root in zip(items, fixed):
                    if root != given:
                        print("  " + ui("plc_url_root", given=given, root=root))
                items = fixed
        return items
    if kind == "bool":
        if isinstance(raw, bool):
            return raw
        s = str(raw).lower()
        if s in YES:
            return True
        if s in NO:
            return False
        raise ValueError(ui("plc_bad_bool"))
    if kind == "int":
        if raw == "" or raw is None:
            return None
        try:
            n = int(raw)
        except (TypeError, ValueError):
            raise ValueError(ui("plc_bad_int"))
        if isinstance(q.get("min"), int) and n < q["min"]:
            raise ValueError(ui("plc_bad_min", min=q["min"]))
        return n
    value = "" if raw is None else str(raw)
    if kind == "enum":
        choices = [str(c) for c in q["choices"]]
        if value not in choices:
            raise ValueError(ui("plc_bad_choice", value=value, choices=" | ".join(c or '""' for c in choices)))
        return value
    if kind == "url" and value and not re.match(r"^https?://\S+$", value):
        raise ValueError(ui("plc_bad_url", value=value))
    if q.get("normalize") and value:
        root, extras = normalize(q, value)
        if root != value:
            print("  " + ui("plc_url_root", given=value, root=root))
            value = root
        if extras:
            URL_EXTRAS[q["id"]] = extras
    if kind == "secret-name" and value:
        value = value.upper().replace("-", "_")
        if not IDENT_RE.match(value):
            raise ValueError(ui("plc_bad_secret_name", value=value))
    if kind == "string" and value and q.get("pattern") and not re.match(q["pattern"], value):
        raise ValueError(ui("plc_bad_pattern", value=value, pattern=q["pattern"]))
    return value


# ── repository detection (the `detect` field) ───────────────────────────────────

def _dev_url(root):
    f = root / CONVENTIONS
    if not f.is_file():
        return None
    text = f.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"^## Deploy\b.*?$(.*?)(?=^## )", text + "\n## ", re.M | re.S)
    if m:
        u = re.search(r"https?://[^\s`)>|]+", m.group(1))
        if u:
            return u.group(0)
    return None


def detect(rule, root):
    """A value read from the project for a question's `detect`: a built-in fact (`project_name`, `dev_url`), or
    the plugin's own rules from its `setup.json` — the first rule whose file exists (and whose `pattern`
    matches) gives the value; a built-in fact as the list's last item is the fallback (see `detect_hit`)."""
    return detect_hit(rule, root)[0]


def detect_hit(rule, root):
    """(value, from_file): `from_file` is True when a file rule of the plugin gave the value — that beats the
    code's default; a built-in fact (alone, or as the fallback at the end of the list) only fills an empty value."""
    if rule == "project_name":
        return root.name, False
    if rule == "dev_url":
        return _dev_url(root), False
    rules = rule if isinstance(rule, list) else []
    fallback = rules[-1] if rules and isinstance(rules[-1], str) else None
    for r in rules[:-1] if fallback else rules:
        for name in (r["file"] if isinstance(r["file"], list) else [r["file"]]):
            f = root / name
            if not f.is_file():
                continue
            if "value" in r:
                return r["value"], True
            m = re.search(r["pattern"], f.read_text(encoding="utf-8", errors="replace"), re.M)
            if m:
                return m.group(1), True
    return (detect_hit(fallback, root)[0], False) if fallback else (None, False)


# ── conventions.md lines ────────────────────────────────────────────────────────

def conventions_values(root):
    from alespec_plugin import reference_pointers
    f = root / CONVENTIONS
    text = f.read_text(encoding="utf-8", errors="replace") if f.is_file() else ""
    return {k: reference_pointers(text, k) for k in CONV_LINE_KEYS}


def _line_block(kind, value):
    label = ui(CONV_LINE_KEYS[kind])
    items = value if isinstance(value, list) else [value]
    items = [str(x) for x in items if not _empty(x)]
    if len(items) == 1:
        return [f"- **{label}:** {items[0]}"]
    return [f"- **{label}:**"] + [f"  - {x}" for x in items]


def write_conventions(root, lines):
    """The plugins' `conventions.md` lines: replace the existing line, or add a new line at the end of the
    section; if there is no `conventions.md`, write the partial (`Setup state: plugins-only`) form. Returns the
    labels of the changed lines."""
    from alespec_plugin import _REFERENCE_LINE_RES
    lines = {k: v for k, v in lines.items() if not _empty(v)}
    if not lines:
        return []
    path = root / CONVENTIONS
    head = f"## {sec('cv_references')}"
    if not path.is_file():
        body = [f"# {ui('plc_conventions_title')}", "",
                f"**{fld('f_conventions_format')}:** {CONVENTIONS_FORMAT}",
                f"**Setup state:** {SETUP_PLUGINS_ONLY}", "",
                SETUP_STATE_NOTE.format(cmd=f"{command_prefix()}as-project-setup"), "", head, ""]
        for kind in CONV_LINE_KEYS:
            if kind in lines:
                body += _line_block(kind, lines[kind])
        path.write_text("\n".join(body) + "\n", encoding="utf-8")
        return [ui(CONV_LINE_KEYS[k]) for k in CONV_LINE_KEYS if k in lines]
    from alespec_plugin import reference_pointers
    text = path.read_text(encoding="utf-8")
    rows = text.split("\n")
    changed = []
    for kind in CONV_LINE_KEYS:
        if kind not in lines:
            continue
        # same value (the list of pointers): leave the line untouched, including its explanatory tail
        new = [str(x).strip() for x in (lines[kind] if isinstance(lines[kind], list) else [lines[kind]])
               if not _empty(x)]
        if reference_pointers("\n".join(rows), kind) == new:
            continue
        changed.append(kind)
        block = _line_block(kind, lines[kind])
        rx = _REFERENCE_LINE_RES[kind]
        at = next((i for i, r in enumerate(rows) if rx.match(r)), None)
        if at is not None:
            indent = len(re.match(r"[ \t]*", rows[at]).group(0))
            end = at + 1
            while end < len(rows) and rows[end].strip() and len(re.match(r"[ \t]*", rows[end]).group(0)) > indent \
                    and re.match(r"^[ \t]*[-*][ \t]", rows[end]):
                end += 1
            rows[at:end] = block
            continue
        start = next((i for i, r in enumerate(rows) if r.strip() == head), None)
        if start is None:
            while rows and not rows[-1].strip():
                rows.pop()
            rows += ["", head, ""] + block + [""]
            continue
        end = next((i for i in range(start + 1, len(rows)) if rows[i].startswith("## ")), len(rows))
        last = end
        while last > start + 1 and not rows[last - 1].strip():
            last -= 1
        rows[last:last] = block
    if changed:
        # the end of the file stays as it was (`split` / `join` round-trips it)
        path.write_text("\n".join(rows), encoding="utf-8")
    return [ui(CONV_LINE_KEYS[k]) for k in changed]


# ── building an instance ────────────────────────────────────────────────────────

def targets(q):
    """The question's target keys (for a question with `sets`, the keys it sets)."""
    if q.get("keys"):
        return list(q["keys"])
    if "key" in q:
        if q["key"] is None:
            return sorted({k for v in (q.get("sets") or {}).values() for k in v})
        return [q["key"]]
    return [q["id"]]


def _secret_keys(settings):
    return {k for k in settings if k.endswith("_env")}


def secret_names(cfg):
    s = cfg.get("plugin_settings") or {}
    return {v for k, v in s.items() if k.endswith("_env") and isinstance(v, str) and v}


class Draft:
    """An instance being created (or rewritten): the config, the fan-out branch, the answers."""

    def __init__(self, code, cfg, spec=None, fanout=None, name=None, conv=None, existing_instructions=None):
        self.code = code
        self.cfg = json.loads(json.dumps(cfg))      # deep copy: nested defaults must not be shared
        self.spec = spec or {}
        self.fixed = set((self.spec.get("set") or {}))
        self.fanout = fanout
        self.name = name
        self.answers = {}
        self.conv = dict(conv or {})
        self.conv_set = {}
        self.task = None
        self.existing_instructions = existing_instructions
        for key, value in (self.spec.get("set") or {}).items():
            self.put(key, value, {})

    @property
    def settings(self):
        return self.cfg.setdefault("plugin_settings", {})

    def lookup(self, key):
        if key in self.answers:
            return self.answers[key]
        if self.fanout and key == self.fanout[0]:
            return self.fanout[1]
        if key == "@run":
            return [e.get("point") for e in self.cfg.get("run") or []]
        if key == "@teardown":
            return [e.get("point") for e in self.cfg.get("teardown") or []]
        if key == "@on_fatal":
            return self.cfg.get("on_fatal", "stop")
        if key == "@timeout":
            return self.cfg.get("timeout")
        if key.startswith("conventions:"):
            return self.conv.get(key.split(":", 1)[1]) or []
        if key.startswith("file:"):
            return self.task or ""
        cur = self.settings
        for part in key.split("."):
            if not isinstance(cur, dict) or part not in cur:
                return None
            cur = cur[part]
        return cur

    def when_ok(self, q):
        for dep, allowed in (q.get("when") or {}).items():
            v = self.lookup(dep)
            vals = v if isinstance(v, list) else [v]
            if not any(x in allowed for x in vals):
                return False
        return True

    def is_fixed(self, q):
        t = targets(q)
        return bool(t) and all(k in self.fixed for k in t)

    def current(self, q):
        if q.get("sets"):
            for choice, values in q["sets"].items():
                if all(self.lookup(k) == v for k, v in values.items()):
                    return choice
            return None
        return self.lookup(targets(q)[0]) if targets(q) else None

    def _priority(self, q, kind, point):
        if isinstance(q.get("priority"), int):
            return q["priority"]
        for e in (self.cfg.get(kind) or []) + (self.code.defaults.get(kind) or []):
            if e.get("point") == point and isinstance(e.get("priority"), int):
                return e["priority"]
        return pl.DEFAULT_PRIORITY

    def put(self, key, value, q):
        if key in ("@run", "@teardown"):
            kind = key[1:]
            if value and isinstance(value[0], dict):
                self.cfg[kind] = [dict(e) for e in value]
            else:
                self.cfg[kind] = [{"point": p, "priority": self._priority(q, kind, p)} for p in value or []]
        elif key == "@on_fatal":
            self.cfg["on_fatal"] = value
        elif key == "@timeout":
            if value is None:
                self.cfg.pop("timeout", None)
            else:
                self.cfg["timeout"] = value
        elif key.startswith("conventions:"):
            kind = key.split(":", 1)[1]
            self.conv[kind] = value
            self.conv_set[kind] = value
        elif key.startswith("file:"):
            self.task = value
        else:
            parts = key.split(".")
            cur = self.settings
            for part in parts[:-1]:
                cur = cur.setdefault(part, {})
            if q.get("empty") == "omit" and _empty(value):
                cur.pop(parts[-1], None)
            elif value is None:
                cur.pop(parts[-1], None)
            else:
                cur[parts[-1]] = value

    def apply(self, q, value):
        if value is KEEP:
            return
        self.answers[q["id"]] = value
        if q.get("sets"):
            for k, v in q["sets"].get(value, {}).items():
                self.put(k, v, q)
            return
        for key in targets(q):
            self.put(key, value, q)

    def ordered_config(self):
        cfg = self.cfg
        out = {k: cfg[k] for k in pl.FRAMEWORK_FIELDS if k in cfg and k != "plugin_settings"}
        out.update({k: v for k, v in cfg.items() if k not in pl.FRAMEWORK_FIELDS})
        out["plugin_settings"] = cfg.get("plugin_settings") or {}
        return out

    def instructions(self):
        """The text of `instructions.md` from the template (with the developer's sentences), or None."""
        template = self.code.setup.get("instructions_template")
        if not template or _empty(self.task):
            return None
        s = self.settings
        in_ci = ("Skipped in CI (`skip_in_ci: true`)." if s.get("skip_in_ci")
                 else "Run normally where a model is available (the runner skips it where there is none).")
        values = {"instance": self.name, "task": str(self.task).strip(), "server": s.get("server", ""),
                  "tools": ", ".join(s.get("tools") or []), "in_ci": in_ci}
        return template.format_map(_Keep(values))


class _Keep(dict):
    def __missing__(self, key):
        return "{" + key + "}"


# ── asking ──────────────────────────────────────────────────────────────────────

class Asker:
    """Questioning for one `setup` / `update`: the answers file, `--yes`, else the TTY; collects missing answers."""

    def __init__(self, code, text, answers, mode, root):
        self.code, self.text, self.answers, self.mode, self.root = code, text, answers, mode, root
        self.tty = _tty()
        self.missing = []
        self.identifier = None
        self.ident_default = None
        self.model = False          # whether the model may be called (no `--no-model` / `ALESPEC_NO_MODEL`)
        self.suggested = {}         # M10: answers suggested from the free-text request
        self.skip_advanced = False  # the developer declined the advanced questions: they take the recommended value
        self.no_check = False       # `--no-check`: neither the prerequisite check nor the closing check

    def qtext(self, qid):
        if qid == "@fanout":
            return self.text.get("fanout") or {}
        return (self.text.get("questions") or {}).get(qid) or {}

    def _prompt(self, q, label, default, prefix=""):
        t = self.qtext(q["id"])
        print()
        print(f"{prefix}{label}")
        if t.get("help"):
            print(f"    {t['help']}")
        if q["id"] in FOUND and not _empty(default):
            print("    " + ui("plc_found_existing", instance=FOUND[q["id"]]))
        if q["type"] == "enum":
            for n, c in enumerate(q["choices"], 1):
                mark = " *" if c == default else ""
                shown_c = c or '""'
                print(f"    {n}) {shown_c} — {(t.get('choices') or {}).get(c, c)}{mark}")
        elif q["type"] == "points" and q.get("recommend"):
            print("    " + ui("plc_points_recommend", points=", ".join(q["recommend"])))
        if q["type"] == "list" and q.get("item") == "url":
            return self._ask_url_list(q, default)
        while True:
            shown = _show(default)
            try:
                raw = input(f"  > [{shown}] " if shown else "  > ")
            except EOFError:
                raise Stop(ui("plc_aborted"))
            if raw.strip() == "":
                if q.get("required") and _empty(default):
                    print("    " + ui("plc_required"))
                    continue
                return default
            if q["type"] == "enum" and raw.strip().isdigit() and 0 < int(raw) <= len(q["choices"]):
                raw = q["choices"][int(raw) - 1]
            try:
                value = parse_value(q, raw)
            except ValueError as e:
                print(f"    ✗ {e}")
                continue
            if q.get("required") and _empty(value):
                print("    " + ui("plc_required"))
                continue
            if q["type"] == "url" and value and not _probe_ok(q, value):
                continue
            return value

    def _ask_url_list(self, q, default):
        """A list of addresses (any question with `"type": "list", "item": "url"` in a plugin's `setup.json`):
        one address per numbered line, each probed as it is given (`_probe_ok`); an empty line ends the list —
        on the first line it keeps the current list."""
        current = list(default) if isinstance(default, list) else []
        print("    " + ui("plc_list_hint"))
        if current:
            print("    " + ui("plc_list_keep", items=", ".join(current)))
        items = []
        while True:
            try:
                raw = input(f"  {len(items) + 1}> ")
            except EOFError:
                raise Stop(ui("plc_aborted"))
            if not raw.strip():
                if items:
                    break
                if q.get("required") and not current:
                    print("    " + ui("plc_required"))
                    continue
                return default
            try:
                given = parse_value(q, raw)
            except ValueError as e:
                print(f"    ✗ {e}")
                continue
            for url in given:
                if url not in items and _probe_ok(q, url):
                    items.append(url)
        if len(items) > 1:
            print("    " + ui("plc_list_got", n=len(items), items=", ".join(items)))
        return items

    def resolve(self, q, default, spec=None, label=None, prefix="", advanced=False):
        """The question's value: from the answers file; the default with `--yes` or for an advanced question;
        asked on a TTY; otherwise it goes on the list of missing answers (with the default)."""
        found, raw = self.answers.get(q["id"], spec)
        if not found and q["id"] in self.suggested:
            if self.tty and not self.answers.yes:
                default = self.suggested[q["id"]]
            else:
                found, raw = True, self.suggested[q["id"]]
        if found:
            try:
                value = parse_value(q, raw)
            except ValueError as e:
                raise Stop(ui("plc_answer_bad", id=q["id"], err=e))
            if q.get("required") and _empty(value):
                raise Stop(ui("plc_answer_required", id=q["id"]))
            return value
        if self.answers.yes or (advanced and (not self.tty or self.skip_advanced)) or (self.answers.given and advanced) \
                or (self.mode == "update" and self.answers.given):
            if q.get("required") and _empty(default):
                self.missing.append(q["id"])
            return default
        if self.tty:
            return self._prompt(q, label or self.qtext(q["id"]).get("label") or q["id"], default, prefix)
        self.missing.append(q["id"])
        return default

    def ask_identifier(self, recommend):
        if self.identifier:
            return self.identifier
        raw = self.answers.identifier
        if raw is None and "identifier" in self.suggested:
            if self.tty and not self.answers.yes:
                recommend = str(self.suggested["identifier"]).upper().replace("-", "_")
            else:
                raw = self.suggested["identifier"]
        if raw is None and (self.answers.yes or (self.mode == "update" and self.answers.given)):
            raw = recommend
        if raw is None and self.tty:
            print()
            print(ui("plc_ident_label"))
            print("    " + ui("plc_ident_help"))
            while True:
                try:
                    got = input(f"  > [{recommend}] ").strip() or recommend
                except EOFError:
                    raise Stop(ui("plc_aborted"))
                got = got.upper().replace("-", "_")
                if IDENT_RE.match(got):
                    raw = got
                    break
                print("    ✗ " + ui("plc_bad_ident", value=got))
        if raw is None:
            self.missing.append("identifier")
            self.identifier = recommend
            return recommend
        value = str(raw).upper().replace("-", "_")
        if not IDENT_RE.match(value):
            raise Stop(ui("plc_bad_ident", value=value))
        self.identifier = value
        return value


    # ── the model (M8, M9) ──

    def model_task(self, sentences, d):
        """M8: the *Task* part of `instructions.md` from the developer's sentences (in English); fallback: the
        sentences verbatim in the template."""
        if not self.model or not isinstance(sentences, str) or not sentences.strip():
            return sentences
        prompt = M8_PROMPT.format(code=self.code.name, name=d.name, sentences=sentences.strip(), out="{out}")
        task = agent_call.call("instructions", prompt, _parse_task, self.root)
        if task is None:
            print("  " + ui("plc_m8_fallback"))
            return sentences
        print("  " + ui("plc_m8_proposal"))
        for line in task.splitlines():
            print(f"    | {line}")
        if self.tty and not self.answers.yes and not _confirm(ui("plc_accept")):
            return sentences
        return task

    def model_tools(self, d, purpose=""):
        """M9: the tools of `server` that fit the question's purpose, from the session of EVERY installed agent
        that sees the server — the plugin is shared by every agent, and the same server may name its tools
        differently on each client (e.g. the Claude connector and mcp.atlassian.com): the union is the question's
        default (at run time an agent uses those of the list its server offers). Fallback: a manual list."""
        server = d.lookup("server")
        if not self.model or not server:
            return None
        found = []
        chosen = os.environ.get(cli.CHOSEN_ENV)
        try:
            for agent, _base in cli.installed_platforms(self.root):
                os.environ[cli.CHOSEN_ENV] = agent       # `agent_call` calls the chosen agent
                _agent, sees = agent_call.sees_project_mcp(self.root, server)
                if not sees:
                    print("  " + ui("plc_m9_no_mcp", agent=agent, server=server))
                    continue
                print("  " + ui("plc_m9_asking", server=server, agent=agent))
                tools = agent_call.call("tools", M9_PROMPT.format(server=server, purpose=purpose or "—", out="{out}"),
                                        lambda text: _parse_tools(text, server), self.root)
                if tools is None:
                    print("  " + ui("plc_m9_fallback", server=server))
                    continue
                print("  " + ui("plc_m9_proposal", server=server, tools=", ".join(tools)) + f" ({agent})")
                found += [t for t in tools if t not in found]
        finally:
            if chosen is None:
                os.environ.pop(cli.CHOSEN_ENV, None)
            else:
                os.environ[cli.CHOSEN_ENV] = chosen
        return found or None


def _parse_task(text):
    data = agent_call.parse_json_object(text)
    task = data.get("task")
    if not isinstance(task, str) or not task.strip():
        raise ValueError('"task" is missing or empty')
    if "```" in task or len(task) > 3000:
        raise ValueError('"task" must be plain text, at most 3000 characters')
    return task.strip()


def _parse_tools(text, server):
    data = agent_call.parse_json_object(text)
    if data.get("server_visible") is not True:
        raise ValueError(f"the MCP server `{server}` is not visible in the session")
    tools = data.get("tools")
    if not isinstance(tools, list) or not tools or not all(isinstance(t, str) and t.strip() for t in tools):
        raise ValueError('"tools" must be a non-empty list of names')
    out = []
    for t in tools:
        t = t.strip()
        if t.startswith("mcp__") and t.count("__") >= 2:      # Claude Code form: mcp__<server>__<tool>
            t = t.split("__", 2)[2]
        if t not in out:
            out.append(t)
    return out


def _parse_answers(text, questions, extra):
    """M10: the suggested answers — only the schema's questions (plus the fan-out and the identifier), each
    validated by the question's type."""
    data = agent_call.parse_json_object(text)
    answers = data.get("answers")
    if not isinstance(answers, dict):
        raise ValueError('"answers" must be an object')
    qmap = {q["id"]: q for q in questions}
    out = {}
    for k, v in answers.items():
        if k == "identifier":
            value = str(v).upper().replace("-", "_")
            if not IDENT_RE.match(value):
                raise ValueError(f"identifier: {value}")
            out[k] = value
        elif k in extra:
            if str(v) not in extra[k]:
                raise ValueError(f"{k}: not one of {', '.join(extra[k])}")
            out[k] = str(v)
        elif k in qmap:
            if k.startswith("file:"):
                raise ValueError(f"{k}: not answerable here")
            out[k] = parse_value(qmap[k], v)
        else:
            raise ValueError(f"unknown question id: {k}")
    return out


def _confirm(question):
    try:
        raw = input(f"  {question} ").strip().lower()
    except EOFError:
        return True
    return raw in ("",) + YES


def _ident_recommend(code, root, own=None):
    """The recommended secret identifier: the instance's own (`update`), that of an existing instance of the
    code, the schema's `identifier`, or the code's name."""
    suffixes = [q["suffix"] for q in code.setup["questions"] if q["type"] == "secret-name"]
    base = _plugins_dir(root)
    cfgs = [own] if own else []
    if base.is_dir():
        cfgs += [c for c in (_read_cfg(d) for d in sorted(base.iterdir()) if d.is_dir())
                 if c and c.get("plugin") == code.name]
    for cfg in cfgs:
        for name in sorted(secret_names(cfg)):
            for suf in suffixes:
                if name.endswith("_" + suf) and len(name) > len(suf) + 1:
                    return name[: -len(suf) - 1]
    return code.setup.get("identifier") or code.name.upper().replace("-", "_")


def _read_cfg(d):
    try:
        data = json.loads((Path(d) / pl.CONFIG_NAME).read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


# question ID → the instance whose existing value we recommend (the question shows where it comes from)
FOUND = {}
REUSE_TYPES = ("url", "string", "list", "int", "enum", "bool")


def _existing_value(q, d, root):
    """The value of an already configured instance of the same code for this question: (value, instance) or
    None. First from an instance with the same role (same name without the sequence number, e.g. `jira-move`),
    most recent first; then from any. A question with `sets` (e.g. where it runs) is read from the instance's
    switches. Binding (`@…`), `file:` and `conventions:` questions are skipped (they are not the instance's own
    values)."""
    if q["type"] not in REUSE_TYPES or q["id"].startswith(("@", "file:", "conventions:")):
        return None
    base = _plugins_dir(root)
    role = re.sub(r"^\d+-", "", d.name or "")
    folders = [f for f in sorted(base.iterdir(), reverse=True) if f.is_dir() and f.name != d.name] \
        if base.is_dir() else []
    folders.sort(key=lambda f: re.sub(r"^\d+-", "", f.name) != role)     # stable: same role first
    for folder in folders:
        cfg = _read_cfg(folder)
        if not cfg or cfg.get("plugin") != d.code.name:
            continue
        value = Draft(d.code, cfg).current(q)
        if isinstance(value, str) and q.get("normalize"):
            # an older instance may still hold a page URL (from before trimming): recommend the root here too
            value = normalize(q, value)[0]
        if not _empty(value):
            return value, folder.name
    return None


def _default(q, d, mode, root):
    if q["id"].startswith("file:") and mode == "update" and d.existing_instructions is not None:
        return KEEP
    cur = d.current(q)
    if mode == "update" and not _empty(cur):
        return cur
    if q.get("type") == "secret-name":
        return cur
    if q.get("from_map"):
        m = d.lookup(q["from_map"]) or {}
        pts = [p for p in m if p in pl.POINT_NAMES] if isinstance(m, dict) else []
        if pts:
            return pts
    if mode == "setup" and not d.is_fixed(q):
        found = _existing_value(q, d, root)
        if found:
            FOUND[q["id"]] = found[1]
            return found[0]
    if "default" in q:
        return q["default"]
    if q.get("detect"):
        found, from_file = detect_hit(q["detect"], root)
        # a plugin's own detection rule beats the code's default; a built-in fact only fills an empty value
        if found is not None and (_empty(cur) or from_file):
            return found
    return cur


def interview(asker, drafts, only_keys=None):
    """The schema's questions for the instances, in order. `only_keys`: only these (`update --set`)."""
    code, root = asker.code, asker.root
    questions = code.setup["questions"]
    advanced = [q for q in questions if q.get("advanced")]
    want_advanced = None
    asked = set()
    if only_keys is None and drafts:
        run_prereq(asker, drafts[0])            # a plugin whose prerequisites need no answer
    for q in questions:
        if only_keys is not None and q["id"] not in only_keys:
            continue
        if only_keys is None:
            here = [d for d in drafts if not d.is_fixed(q) and d.when_ok(q)]
        elif len(drafts) == 1:
            here = list(drafts)
        else:                       # `--set` on a group: only where the question applies (other members unchanged)
            here = [d for d in drafts if not d.is_fixed(q) and d.when_ok(q)]
        if not here:
            continue
        is_adv = bool(q.get("advanced")) and only_keys is None
        if is_adv and asker.tty and not asker.answers.yes and not asker.answers.given:
            if want_advanced is None:
                want_advanced = _ask_advanced(len(advanced))
                # declined: every advanced question still takes its recommended value (the detected one too), unasked
                asker.skip_advanced = not want_advanced
        label = asker.qtext(q["id"]).get("label") or q["id"]
        if q["type"] == "secret-name":
            found, _raw = asker.answers.get(q["id"])
            if not found:
                ident = asker.ask_identifier(asker.ident_default)
                for d in here:
                    d.apply(q, f"{ident}_{q['suffix']}")
                continue
        groups = [here] if q.get("shared") or len(drafts) == 1 else [[d] for d in here]
        for group in groups:
            d0 = group[0]
            prefix = f"[{d0.name}] " if len(groups) > 1 else ""
            spec = (d0.spec or {}).get("name")
            default = _default(q, d0, asker.mode, root)
            if q.get("model") == "tools" and not asker.answers.get(q["id"], spec)[0] \
                    and q["id"] not in asker.suggested and (asker.tty or asker.answers.yes):
                found_tools = asker.model_tools(d0, purpose=asker.qtext(q["id"]).get("help", ""))
                if found_tools:
                    default = found_tools
            URL_EXTRAS.pop(q["id"], None)
            value = asker.resolve(q, default, spec=spec, label=label, prefix=prefix, advanced=is_adv)
            if q.get("model") == "instructions" and value is not KEEP:
                value = asker.model_task(value, d0)
            for d in group:
                d.apply(q, value)
            _apply_extras(asker, q, group, asked, only_keys)
            if value is not KEEP:
                run_prereq(asker, d0, after=q["id"])
        asked.add(q["id"])


def _apply_extras(asker, q, group, asked, only_keys=None):
    """The other answers read from a normalized URL: for an already answered question (the Sonar scheme and
    port; with `update --set` also for one not asked) it goes into the instances; for a later question it
    becomes the suggestion (on a terminal the default; non-interactively the answer, if the answers file
    does not provide one)."""
    extras = URL_EXTRAS.pop(q["id"], None) or {}
    by_id = {x["id"]: x for x in asker.code.setup["questions"]}
    shown = []
    for qid, value in extras.items():
        other = by_id.get(qid)
        if not other:
            continue
        if qid in asked or (only_keys is not None and qid not in only_keys):
            for d in group:
                d.apply(other, value)
        elif asker.answers.get(qid)[0]:
            continue
        else:
            asker.suggested[qid] = value
        shown.append(f"{qid}={value if value != '' else chr(34) * 2}")
    if shown:
        print("  " + ui("plc_url_extras", values=", ".join(shown)))


def _ask_advanced(n):
    try:
        raw = input(f"\n{ui('plc_advanced_ask', n=n)} ").strip().lower()
    except EOFError:
        return False
    return raw in YES


# ── commands ────────────────────────────────────────────────────────────────────

def _parser(sub):
    return argparse.ArgumentParser(prog=f"{cli.entry()} plugin {sub}", description=ui(f"plc_desc_{sub}"))


def _answer_flags(ap):
    ap.add_argument("--answers", metavar="FILE.json", help=ui("plc_h_answers"))
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE", help=ui("plc_h_set"))
    ap.add_argument("--yes", action="store_true", help=ui("plc_h_yes"))
    ap.add_argument("--no-check", action="store_true", help=ui("plc_h_no_check"))
    ap.add_argument("--no-model", action="store_true", help=ui("plc_h_no_model"))


def _instance_dir(name, root):
    d = _plugins_dir(root) / name
    if not name or not d.is_dir():
        known = [p.name for p in sorted(_plugins_dir(root).glob("*")) if p.is_dir()] if _plugins_dir(root).is_dir() else []
        near = difflib.get_close_matches(name or "", known, n=1)
        raise Stop(ui("plc_no_instance", name=name, hint=(ui("pl_point_hint", name=near[0]) if near else ""),
                      entry=cli.entry()))
    return d


def _load_code(code_name, root):
    codes = pl.installed_codes()
    if code_name not in codes:
        raise Stop(ui("plc_code_not_installed", code=code_name, cmd=_install_cmd(code_name, root),
                      installed=", ".join(sorted(codes)) or "—"))
    code = codes[code_name]
    if isinstance(code, pl.PluginError):
        raise Stop(str(code))
    try:
        code = pl.validate_code(code.dir, setup=True)
    except pl.PluginError as e:
        raise Stop(str(e))
    invalid = pl.setup_text(code.dir, lang()).get("invalid_url")
    for q in code.setup["questions"]:
        if isinstance(q.get("normalize"), dict) and invalid:
            q["normalize"]["_invalid"] = invalid       # the plugin's own text for an address `require` refuses
    return code


def _next_number(root):
    base = _plugins_dir(root)
    nums = [int(m.group(1)) for p in (base.iterdir() if base.is_dir() else []) if (m := pl.INSTANCE_RE.match(p.name))]
    return max(nums, default=0) + 1


def _valid_name(full, root):
    m = pl.INSTANCE_RE.match(full)
    if not m or len(full) > pl.INSTANCE_MAX:
        raise Stop(ui("pl_instance_name", name=full, max=pl.INSTANCE_MAX))
    if (_plugins_dir(root) / full).exists():
        raise Stop(ui("plc_name_taken", name=full))
    return full


def _fail_missing(asker):
    if asker.missing:
        raise Stop(ui("plc_missing", keys=", ".join(dict.fromkeys(asker.missing)), entry=cli.entry()))


def _write(drafts, root):
    """Write the instances and the `conventions.md` lines to disk; returns the changed `conventions.md` lines."""
    for d in drafts:
        folder = _plugins_dir(root) / d.name
        pl.write_json(folder / pl.CONFIG_NAME, d.ordered_config())
        text = d.instructions()
        if text:
            (folder / INSTRUCTIONS).write_text(text, encoding="utf-8")
    lines = {}
    for d in drafts:
        lines.update(d.conv_set)
    return write_conventions(root, lines)


def _check(names, root):
    worst = 0
    for name in names:
        print()
        print(ui("plc_check_head", name=name))
        rc = cli.run_script("plugin-run.py", ["--check", name], root)
        worst = max(worst, 1 if rc else 0)
    return worst


def _shared_names(drafts, root):
    """{secret name: [other existing instances]} — a shared name is either intended (same account) or a clash."""
    mine = {d.name for d in drafts}
    used = {}
    base = _plugins_dir(root)
    for folder in (sorted(base.iterdir()) if base.is_dir() else []):
        if folder.is_dir() and folder.name not in mine:
            for n in secret_names(_read_cfg(folder) or {}):
                used.setdefault(n, []).append(folder.name)
    return used


def _summary(drafts, conv_lines, root, used=None):
    print()
    used = used or {}
    for d in drafts:
        pts = ", ".join(e["point"] for e in d.cfg.get("run") or []) or "—"
        state = "" if d.cfg.get("enabled", True) else f" ({ui('plc_disabled')})"
        print(ui("plc_written", name=d.name, code=d.code.name, points=pts) + state)
        names = sorted(secret_names(d.cfg))
        if names:
            print("    " + ui("plc_secret_names", names=", ".join(names)))
        for n in names:
            if n in used:
                print("    " + ui("plc_secret_shared", name=n, instances=", ".join(used[n])))
    for label in conv_lines:
        print(ui("plc_conv_written", label=label, path=CONVENTIONS))


SECRET_FILE = ".alespec-secrets/local.env"


def _secret_hint(name):
    for end, key in (("_USER", "plc_secret_hint_user"), ("_TOKEN", "plc_secret_hint_token"),
                     ("_PASSWORD", "plc_secret_hint_token"), ("_URL", "plc_secret_hint_url")):
        if name.endswith(end):
            return ui(key)
    return ""


def _secret_target(root, name):
    """Where the secret goes: the file in `.alespec-secrets/` where the name stands as an empty line;
    otherwise `local.env`."""
    from secrets_env import SECRETS_DIR, parse_line
    folder = Path(root) / SECRETS_DIR
    for f in sorted(folder.iterdir()) if folder.is_dir() else []:
        if f.is_file() and f.name != "README.md":
            try:
                lines = f.read_text(encoding="utf-8").splitlines()
            except (OSError, UnicodeDecodeError):
                continue
            if any((parse_line(x) or ("", ""))[0] == name for x in lines):
                return f
    return Path(root) / SECRET_FILE


def _secret_file_safe(root, target):
    """The secrets file must not end up in the repo: never write to a tracked or non-ignored file in a git worktree."""
    import subprocess
    rel = target.relative_to(root).as_posix()

    def git(*a):
        try:
            return subprocess.run(["git", "-C", str(root), *a], capture_output=True, text=True).returncode
        except OSError:
            return None
    if git("rev-parse", "--is-inside-work-tree") != 0:
        return True
    return git("ls-files", "--error-unmatch", rel) != 0 and git("check-ignore", "-q", rel) == 0


def store_secret(root, name, value):
    """Write `NAME=value` into the secrets file: in place of the existing (empty or old) line, otherwise at the
    end of `local.env` (the file is created, readable only by its owner). Never prints the value. → the file's
    path, or None if the file could end up in the repo."""
    from secrets_env import parse_line
    root = Path(root)
    target = _secret_target(root, name)
    if not _secret_file_safe(root, target):
        return None
    target.parent.mkdir(parents=True, exist_ok=True)
    new = not target.is_file()
    lines = [] if new else target.read_text(encoding="utf-8").splitlines()
    line = f"{name}={value}"
    for i, x in enumerate(lines):
        if (parse_line(x) or ("", ""))[0] == name:
            lines[i] = line
            break
    else:
        if new:
            lines.append(ui("plr_secret_file_head"))
        lines.append(line)
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    if new:
        try:
            os.chmod(target, 0o600)
        except OSError:
            pass
    return target


def ask_secrets(drafts, root, asker):
    """End of `setup` / `update`: the instances' still-empty secrets, with hidden input on a terminal
    (`prompt_secrets`). Non-interactively (`--answers`, `--set`, `--yes`, no TTY) it does not ask — the agent
    does not handle secrets."""
    if not asker.tty or asker.answers.yes or asker.answers.given:
        return
    prompt_secrets(list(dict.fromkeys(n for d in drafts for n in sorted(secret_names(d.cfg)))), root)


def prompt_secrets(names, root):
    """The secrets for the names, one by one, with visible input (`input`): asks for those still empty; does
    not ask again for one already set — asks whether to keep it (Enter: yes; `n`: asks for a new one and
    replaces it; a value coming from an environment variable stays). The typed value goes into a file in
    `.alespec-secrets/` (`store_secret`), never printed. Enter on an empty one: skip it (fill in later with an
    editor). → [the saved names]."""
    from alespec_doctor import secret_state
    saved = []
    if not names:
        return saved
    states = {n: secret_state(Path(root), n) for n in names}
    print()
    print(ui("plc_secret_ask_head", file=SECRET_FILE))
    for name in names:
        state, where = states[name]
        hint = _secret_hint(name)
        label = f"  {name}{' (' + hint + ')' if hint else ''}"
        try:
            if state == "env":
                print(label + ": " + ui("plc_secret_env_kept"))
                continue
            if state == "file":
                raw = input(label + ": " + ui("plc_secret_keep_ask", file=where) + " ").strip().lower()
                if raw in ("", "y", "yes", "i", "igen"):
                    print("    " + ui("plc_secret_kept", name=name))
                    continue
            value = input(f"{label}: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            print("  " + ui("plc_secret_ask_stop", file=SECRET_FILE))
            return saved
        if not value:
            print("    " + (ui("plc_secret_kept", name=name) if state == "file"
                            else ui("plc_secret_skipped", name=name, file=SECRET_FILE)))
            continue
        target = store_secret(root, name, value)
        if target is None:
            print("    " + ui("plc_secret_unsafe", file=SECRET_FILE))
            return saved
        saved.append(name)
        print("    " + ui("plc_secret_saved", name=name, file=target.relative_to(Path(root)).as_posix()))
    return saved


def _existing_choice(code, root, a):
    """Before `setup`, on a terminal: if the code already has an instance, asks — modify an existing one
    (`update`), create a new instance, or quit. For modification the list starts with the groups
    (`groups.json`: instances created together by one setup — shared questions asked once), then the
    instances one by one. Non-interactively (`--answers` / `--set` / `--yes`) it does not ask. → None (new),
    "cancel", or the `update` arguments."""
    if not _tty() or a.answers or a.set or a.yes:
        return None
    base = _plugins_dir(root)
    have = [f.name for f in sorted(base.iterdir()) if f.is_dir() and (_read_cfg(f) or {}).get("plugin") == code.name] \
        if base.is_dir() else []
    if not have:
        return None
    print(ui("plc_exists_head", code=code.name, n=len(have), names=", ".join(have)))
    opts = [("update", ui("plc_exists_update")), ("new", ui("plc_exists_new")), ("cancel", ui("plc_exists_cancel"))]
    for i, (_, label) in enumerate(opts, 1):
        print(f"    {i}) {label}{' *' if i == 1 else ''}")
    pick = _pick_number(len(opts), 1)
    if pick is None or pick == 3:
        return "cancel"
    if pick == 2:
        return None
    entries = []
    for g in pl.read_groups(root):
        members = [n for n in g["instances"] if n in have]
        if len(members) > 1:
            entries.append((ui("plc_exists_group", n=len(members), names=", ".join(members), id=g["id"]),
                            [members[0], "--group"]))
    entries += [(name, [name]) for name in have]
    if len(entries) == 1:
        return entries[0][1]
    print(ui("plc_exists_which"))
    for i, (label, _) in enumerate(entries, 1):
        print(f"    {i}) {label}{' *' if i == 1 else ''}")
    pick = _pick_number(len(entries), 1)
    return "cancel" if pick is None else entries[pick - 1][1]


def _pick_number(n, default):
    """A number between 1..n (Enter: the default); Ctrl+C / Ctrl+D → None."""
    while True:
        try:
            raw = input(f"  > [{default}] ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return None
        if not raw:
            return default
        if raw.isdigit() and 1 <= int(raw) <= n:
            return int(raw)
        print("  " + ui("plc_exists_bad"))


def _fan_specs(fan, choice):
    """The instances for one fan-out choice (no choice: every branch, once)."""
    specs = fan["instances"].get(choice)
    if specs is not None:
        return specs
    seen, out = set(), []
    for c in fan["choices"]:
        for s in fan["instances"].get(c) or []:
            if s["name"] not in seen:
                seen.add(s["name"])
                out.append(s)
    return out


def _fan_warning(code, fan, text):
    """At the start of setup: if a choice creates several instances, says up front how many each choice
    creates and at which points — and that the instances of one setup stay together as a group."""
    rows = {c: _fan_specs(fan, c) for c in fan["choices"]}
    if not any(len(v) > 1 for v in rows.values()):
        return
    print()
    print(ui("plc_fan_warn", code=code.name))
    width = max(len(str(c)) for c in rows)
    for c, specs in rows.items():
        parts = []
        for spec in specs:
            run = (spec.get("set") or {}).get("@run") or []
            pts = [e["point"] if isinstance(e, dict) else e for e in run]
            parts.append(f"{spec['name']} ({', '.join(pts) if pts else ui('plc_fan_points_later')})")
        print(f"    {str(c):<{width}} → " + ui("plc_fan_count", n=len(specs)) + (": " + "; ".join(parts) if parts else ""))
    print("  " + ui("plc_fan_group", path=f"{pl.PROJECT_DIR}/{pl.INSTANCE_DIR}/{pl.GROUPS_NAME}"))


def _group_members(root, name):
    """The existing members of the instance's group (in group order); without a group: [name]."""
    g = pl.group_of(root, name)
    members = [n for n in (g or {}).get("instances", []) if (_plugins_dir(root) / n).is_dir()]
    return members if len(members) > 1 else [name]


def _add_group(root, code, choice, names):
    """Record the several instances of one setup as a group in `groups.json` (ID: `<code>-<number>`)."""
    if len(names) < 2:
        return
    groups = pl.read_groups(root)
    used = {g["id"] for g in groups}
    n = 1
    while f"{code.name}-{n}" in used:
        n += 1
    gid = f"{code.name}-{n}"
    groups.append({"id": gid, "code": code.name, "choice": choice, "instances": list(names)})
    pl.write_groups(root, groups)
    print(ui("plc_group_written", id=gid, names=", ".join(names), path=f"{pl.PROJECT_DIR}/{pl.INSTANCE_DIR}/{pl.GROUPS_NAME}"))


def cmd_setup(args):
    ap = _parser("setup")
    ap.add_argument("code")
    ap.add_argument("request", nargs="?", help=ui("plc_h_request"))
    ap.add_argument("--name", help=ui("plc_h_name"))
    _answer_flags(ap)
    a = ap.parse_args(args)
    root = _root()
    code = _load_code(a.code, root)
    if not a.name:
        target = _existing_choice(code, root, a)
        if target == "cancel":
            print(ui("plc_exists_cancelled"))
            return 0
        if target:
            print(ui("plc_exists_to_update", entry=cli.entry(), name=" ".join(target)))
            return cmd_update(target + (["--no-check"] if a.no_check else []) + (["--no-model"] if a.no_model else []))
    schema = code.setup
    text = pl.setup_text(code.dir, lang())
    answers = Answers(a.answers, a.set, a.yes)
    asker = Asker(code, text, answers, "setup", root)
    asker.no_check = a.no_check
    asker.model = not a.no_model and not agent_call.disabled()
    fan = schema.get("fanout")
    if a.request:
        asker.suggested = _model_answers(asker, a.request, fan) or {}
    specs = [{"name": code.name, "set": {}}]
    choice = None
    if fan:
        _fan_warning(code, fan, text)
        fq = {"id": fan["id"], "type": "enum", "choices": fan["choices"], "required": True}
        label = (text.get("fanout") or {}).get("label") or fan["id"]
        asker_q = dict(fq)
        found, raw = answers.get(fan["id"])
        if not found and fan["id"] in asker.suggested and not (asker.tty and not answers.yes):
            found, raw = True, asker.suggested[fan["id"]]
        if found:
            try:
                choice = parse_value(fq, raw)
            except ValueError as e:
                raise Stop(ui("plc_answer_bad", id=fan["id"], err=e))
        elif answers.yes:
            choice = fan.get("default", fan["choices"][0])
        elif asker.tty:
            asker_q["id"] = "@fanout"
            choice = asker._prompt(asker_q, label, asker.suggested.get(fan["id"], fan.get("default")))
        else:
            asker.missing.append(fan["id"])
            choice = fan.get("default", fan["choices"][0])
        specs = _fan_specs(fan, choice)
    allowed = {q["id"] for q in schema["questions"]} | ({fan["id"]} if fan else set())
    answers.check_keys(allowed, {s["name"] for s in specs})
    if a.name and len(specs) > 1:
        raise Stop(ui("plc_name_fanout", n=len(specs), names=", ".join(s["name"] for s in specs)))
    number = _next_number(root)
    conv = conventions_values(root)
    drafts = []
    for i, spec in enumerate(specs):
        base = a.name or spec["name"]
        if not pl.CODE_NAME_RE.match(base):
            raise Stop(ui("pl_instance_name", name=base, max=pl.INSTANCE_MAX))
        if number + i > 99:
            raise Stop(ui("plc_too_many"))
        full = _valid_name(f"{number + i:02d}-{base}", root)
        drafts.append(Draft(code, code.default_config(), spec if fan else None,
                            (fan["id"], choice) if fan else None, full, conv))
    asker.ident_default = _ident_recommend(code, root)
    print(ui("plc_setup_head", code=code.name, intro=text.get("intro", ""),
             names=", ".join(d.name for d in drafts)))
    interview(asker, drafts)
    _fail_missing(asker)
    used = _shared_names(drafts, root)
    conv_lines = _write(drafts, root)
    _summary(drafts, conv_lines, root, used)
    _add_group(root, code, choice, [d.name for d in drafts])
    ask_secrets(drafts, root, asker)
    rc = 0 if a.no_check else _check([d.name for d in drafts], root)
    _next_steps(drafts, root)
    return rc


def _model_answers(asker, request, fan):
    """M10: the schema's answers from the free-text request (the model's suggestion); fallback: the questions
    one by one (`None`)."""
    if not asker.model:
        print("  " + ui("plc_m10_off"))
        return None
    questions = []
    for q in asker.code.setup["questions"]:
        if q["id"].startswith("file:"):
            continue
        t = asker.qtext(q["id"])
        item = {k: q[k] for k in ("id", "type", "choices", "default", "required") if k in q}
        item.update({"label": t.get("label", ""), "help": t.get("help", "")})
        questions.append(item)
    extra = {}
    if fan:
        ft = asker.qtext("@fanout")
        questions.insert(0, {"id": fan["id"], "type": "enum", "choices": fan["choices"],
                             "label": ft.get("label", ""), "help": ft.get("help", "")})
        extra[fan["id"]] = [str(c) for c in fan["choices"]]
    if any(q["type"] == "secret-name" for q in asker.code.setup["questions"]):
        questions.append({"id": "identifier", "type": "string",
                          "help": "the identifier of the secret names: <IDENTIFIER>_<SUFFIX>, capitals"})
    prompt = M10_PROMPT.format(code=asker.code.name, request=request.strip(),
                               questions=json.dumps(questions, ensure_ascii=False, indent=1), out="{out}")
    got = agent_call.call("answers", prompt,
                          lambda text: _parse_answers(text, asker.code.setup["questions"], extra), asker.root)
    if got is None:
        print("  " + ui("plc_m10_fallback"))
        return None
    print("  " + ui("plc_m10_proposal"))
    for k, v in got.items():
        print(f"    {k} = {_show(v)}")
    return got


# ── migrating the old layout ────────────────────────────────────────────────────

def cmd_migrate(args):
    """`migrate [--yes]`: the instances of the old layout (right under `.alespec-plugins/`, with `groups.json`) go
    to `.alespec-plugins/instance/`."""
    ap = _parser("migrate")
    ap.add_argument("--yes", action="store_true", help=ui("plc_h_yes"))
    a = ap.parse_args(args)
    root = _root()
    names = pl.legacy_layout(root)
    if not names:
        print(ui("plc_migrate_nothing"))
        return 0
    dest = _plugins_dir(root)
    where = f"{pl.PROJECT_DIR}/{pl.INSTANCE_DIR}/"
    clash = [n for n in names if (dest / n).exists()]
    if clash:
        raise Stop(ui("plc_migrate_clash", names=", ".join(clash), dest=where))
    if not a.yes:
        if not _tty():
            raise Stop(ui("plc_migrate_yes"))
        if input(ui("plc_migrate_confirm", names=", ".join(names), dest=where) + " ").strip().lower() \
                not in ("y", "yes", "i", "igen"):
            print(ui("plc_migrate_cancelled"))
            return 0
    dest.mkdir(parents=True, exist_ok=True)
    src = Path(root) / pl.PROJECT_DIR
    for n in names:
        shutil.move(str(src / n), str(dest / n))
    print(ui("plc_migrated", names=", ".join(names), dest=where))
    return 0


# ── the plugin's prerequisite check ─────────────────────────────────────────────
# A plugin may ship `prereq.py`: its own check of what must be in place before it can work (e.g. an MCP
# plugin: is the server added on the agent, and is the user signed in). The code and the instances are shared
# by every agent of the project, so the framework runs it for EACH installed agent — in the setup / update
# after the questions named in `prereq_after` of `setup.json` (else before the first question), and before
# `check` — in a terminal (not `--yes`, not with `ALESPEC_PREREQ=0`), with the terminal's stdin and stdout:
#   prereq.py --agent <platform> --root <project> --lang <hu|en> --settings <JSON of the settings>
# First one question: the whole check can be skipped. What to check, the instructions and the waiting are the
# plugin's; exit code 3 = the user quit, 4 = the user skipped that agent to do it later (the closing lines
# remind of every skipped agent, with the command that checks again).
PREREQ_SKIPPED = []


def prereq_call(code_dir, settings, root):
    script = Path(code_dir) / "prereq.py"
    agents = [plat for plat, _base in cli.installed_platforms(root)]
    if not script.is_file() or not agents or not _tty() \
            or os.environ.get("ALESPEC_PREREQ", "").strip() == "0":
        return
    print()
    try:
        raw = input(ui("plc_prereq_ask", code=Path(code_dir).name, agents=", ".join(agents)) + " ").strip().lower()
    except EOFError:
        raw = "s"
    if raw == "q":
        raise Stop(ui("plc_aborted"))
    if raw == "s":
        print("  " + ui("plc_prereq_all_skipped"))
        PREREQ_SKIPPED.extend(a for a in agents if a not in PREREQ_SKIPPED)
        return
    import subprocess
    for agent in agents:
        try:
            rc = subprocess.run([sys.executable, str(script), "--agent", agent, "--root", str(root),
                                 "--lang", lang(), "--settings", json.dumps(settings)]).returncode
        except OSError:
            return
        if rc == 3:
            raise Stop(ui("plc_aborted"))
        if rc == 4 and agent not in PREREQ_SKIPPED:
            PREREQ_SKIPPED.append(agent)


def _remind_skipped(names):
    if PREREQ_SKIPPED:
        print(ui("plc_prereq_skipped", agents=", ".join(PREREQ_SKIPPED), entry=cli.entry(), names=" ".join(names)))


def run_prereq(asker, d0, after=None):
    want = asker.code.setup.get("prereq_after") or []
    if (after is None and want) or (after is not None and after not in want) or asker.answers.yes \
            or asker.no_check:
        return
    settings = dict(d0.settings)
    settings.update({k: v for k, v in d0.answers.items() if not str(k).startswith(("@", "file:", "conventions:"))})
    prereq_call(asker.code.dir, settings, asker.root)


def _next_steps(drafts, root):
    print()
    _remind_skipped([d.name for d in drafts])
    print(ui("plc_next", entry=cli.entry(), cmd=f"{command_prefix()}as-project-setup"))


def cmd_update(args):
    """`update <instance> [--group]`: one instance — or with `--group` its whole group (`groups.json`): shared
    questions once, per-instance questions for each instance. On a terminal, if the instance belongs to a group
    and `--group` is not given, it asks (Enter: the whole group)."""
    ap = _parser("update")
    ap.add_argument("instance")
    ap.add_argument("--group", action="store_true", help=ui("plc_h_group"))
    ap.add_argument("--no-group", action="store_true", help=ui("plc_h_no_group"))
    _answer_flags(ap)
    a = ap.parse_args(args)
    root = _root()
    folder = _instance_dir(a.instance, root)
    group = None if a.no_group else pl.group_of(root, folder.name)
    names = [folder.name]
    if group:
        members = [n for n in group["instances"] if (_plugins_dir(root) / n).is_dir()]
        whole = a.group
        if not whole and _tty() and not (a.answers or a.set or a.yes) and len(members) > 1:
            try:
                raw = input(ui("plc_update_group_ask", id=group["id"], names=", ".join(members)) + " ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                print()
                return 0
            whole = raw in ("",) + tuple(YES)
        if whole:
            names = members
    elif a.group:
        print(ui("plc_update_no_group", name=folder.name))
    drafts, code, cfg0 = [], None, None
    for name in names:
        f = _plugins_dir(root) / name
        cfg = _read_cfg(f)
        if cfg is None or not isinstance(cfg.get("plugin"), str):
            raise Stop(ui("plc_cfg_bad", path=(f / pl.CONFIG_NAME).relative_to(root).as_posix()))
        if code is None:
            code, cfg0 = _load_code(cfg["plugin"], root), cfg
        elif cfg["plugin"] != code.name:
            raise Stop(ui("plc_cfg_bad", path=(f / pl.CONFIG_NAME).relative_to(root).as_posix()))
        base = pl.INSTANCE_RE.match(name).group(2) if pl.INSTANCE_RE.match(name) else name
        spec = None
        fan = code.setup.get("fanout")
        if fan:
            for c in fan["choices"]:
                for s in fan["instances"].get(c) or []:
                    if s["name"] == base:
                        spec = s
        d = Draft(code, cfg, None, None, name, conventions_values(root))
        if spec:
            d.fixed = set(spec.get("set") or {})
            # the role's anchors follow the code: a newer version may bind the role to more anchors (for example
            # the brainstorm's question anchor), and `update` brings an existing instance to them
            if "@run" in (spec.get("set") or {}):
                d.put("@run", spec["set"]["@run"], {})
        instructions = f / INSTRUCTIONS
        if instructions.is_file():
            d.existing_instructions = instructions.read_text(encoding="utf-8")
        d.base = base
        drafts.append(d)
    schema = code.setup
    text = pl.setup_text(code.dir, lang())
    answers = Answers(a.answers, a.set, a.yes)
    allowed = {q["id"] for q in schema["questions"]}
    answers.check_keys(allowed, {d.base for d in drafts})
    asker = Asker(code, text, answers, "update", root)
    asker.no_check = a.no_check
    asker.model = not a.no_model and not agent_call.disabled()
    asker.ident_default = _ident_recommend(code, root, own=cfg0)
    only = None
    if a.set and not a.answers:
        only = {k.split("=", 1)[0].strip() for k in a.set} - {"identifier"}
        if answers.identifier is not None:
            only |= {q["id"] for q in schema["questions"] if q["type"] == "secret-name"}
        answers.yes = True
        asker.tty = False
    print(ui("plc_update_head", name=", ".join(d.name for d in drafts), code=code.name))
    interview(asker, drafts, only_keys=only)
    _fail_missing(asker)
    used = _shared_names(drafts, root)
    conv_lines = _write(drafts, root)
    _summary(drafts, conv_lines, root, used)
    ask_secrets(drafts, root, asker)
    rc = 0 if a.no_check else _check([d.name for d in drafts], root)
    _remind_skipped([d.name for d in drafts])
    return rc


def cmd_schema(args):
    """`plugin schema <code> [--json]`: the setup questions as an agent would ask them — the ID, the type, the
    choices with their text, the recommended value (the schema default or one detected from the project),
    whether it is required, the condition (`when`), the text in the project's language; plus the fan-out and the
    recommended secret identifier. The answers file is built from this:
    `{entry} plugin setup <code> --answers <file.json> --yes`. Writes nothing."""
    ap = _parser("schema")
    ap.add_argument("code")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(args)
    root = _root()
    code = _load_code(a.code, root)
    schema = code.setup
    text = pl.setup_text(code.dir, lang())
    d = Draft(code, code.default_config(), None, None, code.name, conventions_values(root))
    out = {"code": code.name, "version": code.version, "intro": text.get("intro", ""),
           "identifier": _ident_recommend(code, root), "questions": []}
    fan = schema.get("fanout")
    if fan:
        ft = text.get("fanout") or {}
        out["fanout"] = {"id": fan["id"], "choices": fan["choices"], "default": fan.get("default"),
                         "label": ft.get("label", ""), "help": ft.get("help", ""),
                         "choice_texts": ft.get("choices") or {},
                         "instances": {c: [s["name"] for s in fan["instances"].get(c) or []] for c in fan["choices"]}}
    for q in schema["questions"]:
        t = (text.get("questions") or {}).get(q["id"]) or {}
        default = _default(q, d, "setup", root)
        item = {"id": q["id"], "type": q["type"], "label": t.get("label", ""), "help": t.get("help", ""),
                "required": bool(q.get("required")), "advanced": bool(q.get("advanced")),
                "recommendation": None if default is KEEP else default}
        for k in ("choices", "when", "shared", "suffix", "item", "normalize", "recommend"):
            if k in q:
                item[k] = q[k]
        if isinstance(item.get("normalize"), dict):     # the plugin's rule, without the CLI's own additions
            item["normalize"] = {k: v for k, v in item["normalize"].items() if not k.startswith("_")}
        if t.get("choices"):
            item["choice_texts"] = t["choices"]
        if q["id"] in FOUND and not _empty(item["recommendation"]):
            item["from_instance"] = FOUND[q["id"]]
        if q["type"] == "secret-name":
            item["recommendation"] = f"{out['identifier']}_{q['suffix']}"
            item["note"] = ui("plc_schema_secret")
        out["questions"].append(item)
    out["run"] = f"{cli.entry()} plugin setup {code.name} --answers <file.json> --yes"
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    print(f"{code.name} {code.version} — {out['intro']}")
    if fan:
        print(f"  [{fan['id']}] {out['fanout']['label']}: {' | '.join(map(str, fan['choices']))}"
              f" (→ {fan.get('default')})")
    print(f"  [identifier] → {out['identifier']}")
    for item in out["questions"]:
        rec = item["recommendation"]
        flags = ("*" if item["required"] else "") + (" (advanced)" if item["advanced"] else "")
        print(f"  [{item['id']}]{flags} {item['label']} — {item['type']}"
              + (f": {' | '.join(map(str, item['choices']))}" if item.get("choices") else "")
              + (f" (→ {_show(rec)})" if not _empty(rec) else ""))
    print()
    print(out["run"])
    return 0


def cmd_list(args):
    return cli.run_script("plugin_loader.py", ["list", *args])


def cmd_check(args):
    ap = _parser("check")
    ap.add_argument("instance", nargs="?")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--group", action="store_true", help=ui("plc_h_group_delete"))
    a = ap.parse_args(args)
    root = _root()
    if a.all:
        base = _plugins_dir(root)
        names = [p.name for p in sorted(base.iterdir()) if p.is_dir() and not p.name.startswith(".")] \
            if base.is_dir() else []
        if not names:
            print(ui("plc_no_instances", entry=cli.entry()))
            return 0
        worst = 0
        for n in names:
            print(ui("plc_check_head", name=n))
            worst = max(worst, cli.run_script("plugin-run.py", ["--check", n], root))
        return worst
    if not a.instance:
        raise Stop(ui("plc_usage_check", entry=cli.entry()))
    folder = _instance_dir(a.instance, root)
    cfg = _read_cfg(folder) or {}
    codes = pl.installed_codes()
    code = codes.get(cfg.get("plugin")) if isinstance(cfg, dict) else None
    if code is not None and not isinstance(code, Exception):
        prereq_call(code.dir, cfg.get("plugin_settings") or {}, root)
    if a.group:
        return _check(_group_members(root, a.instance), root)
    return cli.run_script("plugin-run.py", ["--check", a.instance], root)


def _toggle(args, on):
    ap = _parser("enable" if on else "disable")
    ap.add_argument("instance")
    ap.add_argument("--group", action="store_true", help=ui("plc_h_group_delete"))
    a = ap.parse_args(args)
    root = _root()
    _instance_dir(a.instance, root)
    for name in (_group_members(root, a.instance) if a.group else [a.instance]):
        folder = _plugins_dir(root) / name
        cfg = _read_cfg(folder)
        if cfg is None:
            raise Stop(ui("plc_cfg_bad", path=(folder / pl.CONFIG_NAME).relative_to(root).as_posix()))
        cfg["enabled"] = on
        pl.write_json(folder / pl.CONFIG_NAME, cfg)
        print(ui("plc_enabled" if on else "plc_disabled_done", name=folder.name))
    return 0


def cmd_rename(args):
    ap = _parser("rename")
    ap.add_argument("instance")
    ap.add_argument("new_name")
    a = ap.parse_args(args)
    root = _root()
    folder = _instance_dir(a.instance, root)
    m = pl.INSTANCE_RE.match(folder.name)
    if not m:
        raise Stop(ui("pl_instance_name", name=folder.name, max=pl.INSTANCE_MAX))
    new = a.new_name
    nm = pl.INSTANCE_RE.match(new)
    if nm:
        if nm.group(1) != m.group(1):
            raise Stop(ui("plc_rename_number", number=m.group(1)))
        new = nm.group(2)
    if not pl.CODE_NAME_RE.match(new):
        raise Stop(ui("pl_instance_name", name=new, max=pl.INSTANCE_MAX))
    full = _valid_name(f"{m.group(1)}-{new}", root)
    folder.rename(folder.parent / full)
    groups = pl.read_groups(root)
    if any(folder.name in g["instances"] for g in groups):
        for g in groups:
            g["instances"] = [full if n == folder.name else n for n in g["instances"]]
        pl.write_groups(root, groups)
    print(ui("plc_renamed", old=folder.name, new=full))
    return 0


def cmd_unset(args):
    """`unset <instance> [--group] [--yes]`: the instance is taken off (its folder and config; the plugin code
    stays) — one instance, or with `--group` its whole group (`groups.json`).
    On a terminal, for a group member without `--group`, it asks: just this one, the whole group, or nothing;
    then the confirmation. Non-interactively `--yes` is required (without `--group`, only the named instance)."""
    ap = _parser("unset")
    ap.add_argument("instance")
    ap.add_argument("--group", action="store_true", help=ui("plc_h_group_delete"))
    ap.add_argument("--no-group", action="store_true", help=ui("plc_h_no_group"))
    ap.add_argument("--yes", action="store_true", help=ui("plc_h_yes"))
    a = ap.parse_args(args)
    root = _root()
    folder = _instance_dir(a.instance, root)
    group = None if a.no_group else pl.group_of(root, folder.name)
    members = [n for n in (group or {}).get("instances", []) if (_plugins_dir(root) / n).is_dir()]
    targets = [folder.name]
    if group and len(members) > 1:
        if a.group:
            targets = members
        elif not a.yes and _tty():
            print(ui("plc_delete_group_head", name=folder.name, id=group["id"], names=", ".join(members)))
            opts = [ui("plc_delete_only", name=folder.name), ui("plc_delete_whole", n=len(members), id=group["id"]),
                    ui("plc_exists_cancel")]
            for i, label in enumerate(opts, 1):
                print(f"    {i}) {label}{' *' if i == 1 else ''}")
            pick = _pick_number(len(opts), 1)
            if pick is None or pick == 3:
                print(ui("plc_not_deleted", name=folder.name))
                return 0
            if pick == 2:
                targets = members
    elif a.group:
        print(ui("plc_delete_no_group", name=folder.name))
    shown = ", ".join(targets)
    paths = [_plugins_dir(root) / n for n in targets]
    mine = set()
    for f in paths:
        mine |= secret_names(_read_cfg(f) or {})
    others = set()
    for d in sorted(_plugins_dir(root).iterdir()):
        if d.is_dir() and d not in paths:
            others |= secret_names(_read_cfg(d) or {})
    orphans = sorted(mine - others)
    if not a.yes:
        if not _tty():
            raise Stop(ui("plc_confirm_needed", name=shown))
        try:
            raw = input(ui("plc_confirm_delete", name=shown) + " ").strip().lower()
        except EOFError:
            raw = ""
        if raw not in YES:
            print(ui("plc_not_deleted", name=shown))
            return 0
    groups = pl.read_groups(root)
    for f in paths:
        shutil.rmtree(f)
        print(ui("plc_deleted", name=f.name))
    hit = next((g for g in groups if folder.name in g["instances"]), None)
    if hit:
        hit["instances"] = [n for n in hit["instances"] if n not in targets]
        pl.write_groups(root, groups)
        print(ui("plc_group_left", id=hit["id"], names=", ".join(hit["instances"]))
              if len(hit["instances"]) > 1 else ui("plc_group_gone", id=hit["id"]))
    if orphans:
        print(ui("plc_orphans", names=", ".join(orphans), path=".alespec-secrets/local.env"))
    return 0


def _wrap(text, indent, width=None):
    import shutil
    import textwrap
    width = width or max(60, min(110, shutil.get_terminal_size((100, 30)).columns - 2))
    return textwrap.fill(" ".join(str(text).split()), width, initial_indent=indent, subsequent_indent=indent)


def _info_value(v):
    if v is None or v == "" or v == []:
        return "—"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, list):
        return ", ".join(str(x) for x in v)
    return str(v)


def cmd_info(args):
    """`plugin info [<code>] [--json]`: a plugin code's card — its description, the anchors it can be bound to
    (where it goes by default, which ones it recommends), its parameters (with their meaning and default) and its
    instances in the project. Without a code: the installed codes. Writes nothing."""
    ap = _parser("info")
    ap.add_argument("code", nargs="?")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(args)
    root = _root()
    paint = pl._paint
    BOLD, DIM, CYAN, GREEN, YELLOW, RED = "1", "2", "36", "32", "33", "31"
    if not a.code:
        codes = pl.installed_codes()
        if not codes:
            print(ui("plc_info_none"))
            return 0
        print(paint(ui("plc_info_list_head"), BOLD))
        for n, c in sorted(codes.items()):
            if isinstance(c, Exception):
                print(f"  {paint('✗', RED)} {n}")
            else:
                print(f"  {paint('✔', GREEN)} {paint(n, CYAN)} {paint(c.version, DIM)} ({c.type}) — {c.summary}")
        print()
        print(ui("plc_info_list_more", entry=cli.entry()))
        return 0
    code = _load_code(a.code, root)
    text = pl.setup_text(code.dir, lang())
    qtext = text.get("questions") or {}
    defaults = code.defaults or {}
    settings = defaults.get("plugin_settings") or {}
    run_def = {b["point"]: b.get("priority") for b in defaults.get("run") or [] if isinstance(b, dict)}
    td_def = {b["point"]: b.get("priority") for b in defaults.get("teardown") or [] if isinstance(b, dict)}
    # a fan-out code (one instance per role: confluence-docbridge, jira, testmo) gets its anchors from the roles:
    # point -> [(role instance, priority)]
    fan = code.setup.get("fanout") or {}
    fan_text = text.get("fanout") or {}
    roles = {}                                 # role instance name -> its run points with priority
    for choice, specs in (fan.get("instances") or {}).items():
        for spec in specs or []:
            binds = (spec.get("set") or {}).get("@run")
            if binds is None:
                binds = defaults.get("run") or []
            roles.setdefault(spec["name"], {"choice": choice,
                                            "run": {b["point"]: b.get("priority") for b in binds if isinstance(b, dict)}})
    by_role = {}
    for rname, r in roles.items():
        for pt, prio in r["run"].items():
            by_role.setdefault(pt, []).append((rname, prio))
    recommend = []
    for q in code.setup["questions"]:
        if q["type"] == "points":
            recommend += [x for x in q.get("recommend") or [] if x not in recommend]
    insts = [i for i in pl.instances(root) if i.code_name == code.name]
    params = []
    for q in code.setup["questions"]:
        t = qtext.get(q["id"]) or {}
        if q["id"] == "@run":
            default = list(run_def)
        elif q["id"].startswith("@"):
            default = defaults.get(q["id"][1:], q.get("default"))
        else:
            default = settings.get(q["id"], q.get("default"))
        if q["id"] == "@on_fatal" and default is None:
            default = pl.ON_FATAL[0]
        params.append({"id": q["id"], "type": q["type"], "label": t.get("label", ""), "help": t.get("help", ""),
                       "required": bool(q.get("required")), "advanced": bool(q.get("advanced")),
                       "default": default, "choices": q.get("choices"), "choice_texts": t.get("choices") or {}})
    if a.json:
        print(json.dumps({"code": code.name, "type": code.type, "version": code.version, "summary": code.summary,
                          "intro": text.get("intro", ""), "description": code.description,
                          "default_points": run_def, "default_teardown": td_def, "recommended_points": recommend,
                          "roles": {n: {"choice": r["choice"], "points": r["run"]} for n, r in roles.items()},
                          "parameters": params,
                          "instances": [{"name": i.name, "enabled": i.enabled, "points": i.points("run")}
                                        for i in insts]}, ensure_ascii=False, indent=2))
        return 0
    rule = paint("─" * 72, DIM)
    print(paint(f" {code.name} ", "1;7;36") + "  " + paint(f"{code.type} · {code.version}", DIM))
    print(rule)
    print(_wrap(text.get("intro") or code.description, "  "))
    print()
    if fan:
        print(paint(ui("plc_info_roles", label=fan_text.get("label") or fan.get("id")), BOLD))
        if fan_text.get("help"):
            print(_wrap(fan_text["help"], "  "))
        for c in fan.get("choices") or []:
            names = [x["name"] for x in (fan.get("instances") or {}).get(c) or []]
            mark = paint(" ←", GREEN) if c == fan.get("default") else ""
            print("  " + paint(c, YELLOW) + f" — {(fan_text.get('choices') or {}).get(c, c)}" + mark
                  + (paint("  → " + ", ".join(names), DIM) if names else ""))
        print()
    # the anchors: every point of the catalog by phase; the default ones and the recommended ones stand out
    print(paint(ui("plc_info_anchors"), BOLD))
    print("  " + paint("● " + ui("plc_info_leg_role" if roles else "plc_info_leg_default"), GREEN) + "   " + paint("◆ " + ui("plc_info_leg_recommend"),
          YELLOW) + "   " + paint("· " + ui("plc_info_leg_other"), DIM))
    width = max(len(ph) for ph, _ in pl.POINTS)
    for phase in dict.fromkeys(ph for ph, _ in pl.POINTS):
        cells = []
        for p in [p for ph, p in pl.POINTS if ph == phase]:
            if p in by_role:
                tag = ", ".join(n + (f" {prio}" if prio is not None else "") for n, prio in by_role[p])
                cells.append(paint("● " + p + f" ({tag})", "1;" + GREEN))
            elif p in run_def and not roles:
                prio = run_def[p]
                cells.append(paint("● " + p + (f" ({prio})" if prio is not None else ""), "1;" + GREEN))
            elif p in td_def:
                cells.append(paint("● " + p + " (teardown)", "1;" + GREEN))
            elif p in recommend:
                cells.append(paint("◆ " + p, YELLOW))
            else:
                cells.append(paint("· " + p, DIM))
        print("  " + paint(phase.upper().ljust(width), BOLD) + "  " + "  ".join(cells))
    if code.type in ("mcp", "agent") or "@on_fatal" in [q["id"] for q in code.setup["questions"]]:
        print("  " + paint(ui("plc_info_on_fatal", points=", ".join(pl.ON_FATAL_POINTS)), DIM))
    print()
    print(paint(ui("plc_info_params"), BOLD))
    for prm in params:
        star = paint(" *", RED) if prm["required"] else ""
        adv = paint(" (" + ui("plc_info_advanced") + ")", DIM) if prm["advanced"] else ""
        print("  " + paint(prm["label"] or prm["id"], "1;" + CYAN) + star + adv + "  " + paint(f"{prm['id']} · {prm['type']}", DIM))
        if prm["help"]:
            print(_wrap(prm["help"], "      "))
        if prm["choices"]:
            for c in prm["choices"]:
                mark = paint(" ←", GREEN) if c == prm["default"] else ""
                print("      " + paint(f"{c or chr(34) * 2}", YELLOW) + f" — {prm['choice_texts'].get(c, c)}" + mark)
        if prm["id"] != "@run" and prm["type"] not in ("secret-name",):
            print("      " + paint(ui("plc_info_default"), DIM) + " " + paint(_info_value(prm["default"]), GREEN))
    print("  " + paint("* " + ui("plc_info_required"), RED))
    print()
    print(paint(ui("plc_info_instances"), BOLD))
    if not insts:
        print("  " + paint(ui("pl_tree_no_instance"), DIM))
    for i in insts:
        st = paint("✔", GREEN) if i.enabled else paint("○", YELLOW)
        print(f"  {st} {paint(i.name, BOLD)}  " + paint(", ".join(i.points("run")) or "—", DIM))
    print(rule)
    print(ui("plc_info_next", entry=cli.entry(), code=code.name))
    return 0


SUBCOMMANDS = {
    "list": (cmd_list, "plc_usage_list"),
    "info": (cmd_info, "plc_usage_info"),
    "schema": (cmd_schema, "plc_usage_schema"),
    "setup": (cmd_setup, "plc_usage_setup"),
    "update": (cmd_update, "plc_usage_update"),
    "check": (cmd_check, "plc_usage_check"),
    "enable": (lambda a: _toggle(a, True), "plc_usage_enable"),
    "disable": (lambda a: _toggle(a, False), "plc_usage_disable"),
    "rename": (cmd_rename, "plc_usage_rename"),
    "unset": (cmd_unset, "plc_usage_unset"),
    "migrate": (cmd_migrate, "plc_usage_migrate"),
}


def plugin_help():
    print(ui("plc_help_title", entry=cli.entry()))
    for name, (_fn, usage) in SUBCOMMANDS.items():
        print("  " + ui(usage, entry=cli.entry()))
    print()
    print(ui("plc_help_more", entry=cli.entry()))
    return 0


@cli.command("plugin", "cli_desc_plugin", "cli_usage_plugin")
def _plugin(args):
    if not args or args[0] in ("-h", "--help", "help"):
        return plugin_help()
    sub, rest = args[0], args[1:]
    if sub not in SUBCOMMANDS:
        print(ui("plc_unknown", name=sub, entry=cli.entry()), file=sys.stderr)
        return 2
    try:
        legacy = pl.legacy_message(_root())
        if legacy and sub not in ("migrate", "schema", "list", "info") and not any(x in ("-h", "--help") for x in rest):
            raise Stop(legacy)
        return SUBCOMMANDS[sub][0](rest) or 0
    except Stop as e:
        sys.stdout.flush()
        print(f"✗ {e}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print(file=sys.stderr)
        print(ui("plc_aborted"), file=sys.stderr)
        return 2
