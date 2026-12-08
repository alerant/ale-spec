#!/usr/bin/env python3
"""`./alespec plugin …` — a plugin-példányok parancsai (a `alespec_cli.py` tölti be).

A kód (`<platform>/scripts/plugins/<kód>/`) az `install-plugin` dolga; itt a projekt példányai
(`.alespec-plugins/<NN>-<név>/config.json`) születnek és változnak, a kód `setup.json`
kérdés-sémája szerint:

    ./alespec plugin list [--json]                   a fa: fázis → pont → példányok (`plugin_loader.py list`)
    ./alespec plugin setup <kód> [--name <név>]      új példány (vagy a séma szétágazása szerint több)
    ./alespec plugin update <példány>                egy meglévő példány paraméterei
    ./alespec plugin check <példány> | --all         a példány próbája (`plugin-run.py --check`)
    ./alespec plugin enable | disable <példány>      be- és kikapcsolás
    ./alespec plugin rename <példány> <új-név>       átnevezés (a sorszám marad)
    ./alespec plugin delete <példány>                törlés megerősítéssel; kiírja a gazdátlan titok-neveket

Válaszok: TTY-n kérdez; nem interaktívan `--answers <fájl.json>`, `--set kulcs=érték` (többször),
`--yes` (a meg nem válaszolt kérdésre az alapérték; a törlés megerősítése). A `setup` és az
`update` végén a `check` fut (`--no-check`: kihagyja). A titok értékét sosem kéri: a configba
csak a változó neve kerül (`<AZONOSÍTÓ>_<VÉGZŐDÉS>`), az üres sort a `check` írja a
`.alespec-secrets/local.env`-be.

A válaszfájl (JSON):

    {"identifier": "ATLASSIAN", "role": "follow", "base_url": "https://example.atlassian.net",
     "instances": {"jira-move": {"transition_map.after_create_pr": "In Review"}}}

a kulcsok a séma kérdés-azonosítói (a szétágazásé is); az `identifier` a titok-nevek azonosítója;
az `instances` alatt egy-egy példány (a séma szerinti neve) saját válaszai.

Kilépő kód: 0 kész (a `check` zöld) · 1 a példány elkészült, a `check` teendőt ír · 2 hibás
hívás vagy válasz — ilyenkor semmi nem íródik.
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


KEEP = object()     # `update`: a meglévő `instructions.md` marad


# A modell feladatai — a kimenet mindig egy JSON-fájl (`{out}`), a motor méri.
M8_PROMPT = """You write the task of an ale-spec plugin instance (plugin `{code}`, instance `{name}`).
The developer described it in their own words (any language):

{sentences}

Rewrite it as the "Task" part of the instance's instructions: plain English, 1-6 sentences, imperative and
concrete (what to check or do, and what counts as a problem). No headings, no Markdown fences, no placeholders.
Write JSON into the file {out}: {{"task": "<the English task text>"}}"""

M9_PROMPT = """List the tools that the MCP server `{server}` offers in THIS session: look at your own tool list,
do not call any tool. Write JSON into the file {out}:
{{"server_visible": true, "tools": ["<tool name as the server names it>", ...]}}
If you see no MCP server with this name, write {{"server_visible": false, "tools": []}}."""

M10_PROMPT = """You fill in the setup answers of the ale-spec plugin `{code}` from the developer's request (any language):

{request}

The questions (JSON; `choices` are the only valid values of an enum; `points` takes a list of anchor names):
{questions}

Answer only what the request says or clearly implies; leave every other question out. Never put a secret value
anywhere (a secret is referred to by its variable name only).
Write JSON into the file {out}: {{"answers": {{"<question id>": <value>, ...}}}}"""


class Stop(Exception):
    """Hibás hívás vagy válasz: a szöveg a stderr-re, `exit 2`, semmi nem íródik."""


def _root():
    return cli.project_root()


def _plugins_dir(root=None):
    return Path(root or _root()) / pl.PROJECT_DIR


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


# ── a válaszok ──────────────────────────────────────────────────────────────────

class Answers:
    """A nem interaktív válaszok: a fájl (`--answers`) és a `--set` párok, a `--yes`."""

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
            value = v       # szöveg; a típus szerinti átalakítás a kérdésé (`parse_value`)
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


# ── az érték ellenőrzése ────────────────────────────────────────────────────────

# a Jira felületének útjai: ami előttük áll, az a Jira gyökere (Data Centeren a kontextus-úttal, pl. `/jira`)
JIRA_UI_PATHS = ("/browse/", "/projects/", "/secure/", "/rest/", "/plugins/", "/issues/", "/software/",
                 "/servicedesk/", "/jira/your-work", "/jira/dashboards", "/jira/core/", "/jira/servicedesk/")


def jira_root(url):
    """Egy bármilyen Jira-oldal címéből (board, backlog, jegy, projekt) a Jira gyökere: Cloudon
    (`*.atlassian.net`) a séma és a host; máshol a felület első ismert útja előtti rész (a kontextus-út marad).
    A plugin ehhez fűzi a `/rest/api/…` utat."""
    from urllib.parse import urlsplit
    u = urlsplit(url.strip())
    base = f"{u.scheme}://{u.netloc}"
    if u.netloc.lower().endswith(".atlassian.net"):
        return base
    path = u.path + "/"
    cut = min((path.find(m) for m in JIRA_UI_PATHS if path.find(m) >= 0), default=-1)
    path = path[:cut] if cut >= 0 else path
    return base + path.rstrip("/")


def parse_value(q, raw):
    """A válasz a kérdés típusa szerint (érték), vagy `ValueError` az okkal."""
    kind = q["type"]
    if isinstance(raw, str):
        raw = raw.strip()
        if raw in EMPTY_WORDS:
            raw = ""
    if kind in ("list", "points"):
        if isinstance(raw, str):
            items = [x.strip() for x in raw.split(",")]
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
    if kind == "url" and value and q.get("normalize") == "jira-root":
        root = jira_root(value)
        if root != value:
            print("  " + ui("plc_url_root", given=value, root=root))
            value = root
    if kind == "secret-name" and value:
        value = value.upper().replace("-", "_")
        if not IDENT_RE.match(value):
            raise ValueError(ui("plc_bad_secret_name", value=value))
    if kind == "string" and value and q.get("pattern") and not re.match(q["pattern"], value):
        raise ValueError(ui("plc_bad_pattern", value=value, pattern=q["pattern"]))
    return value


# ── a repó felismerései (a `detect` mező) ───────────────────────────────────────

def _sonar_key(root):
    f = root / "sonar-project.properties"
    if f.is_file():
        m = re.search(r"^\s*sonar\.projectKey\s*=\s*(\S+)", f.read_text(encoding="utf-8", errors="replace"), re.M)
        if m:
            return m.group(1)
    return None


def _sonar_scanner(root):
    if (root / "pom.xml").is_file():
        return "mvn -B sonar:sonar -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}"
    if (root / "build.gradle").is_file() or (root / "build.gradle.kts").is_file():
        return "./gradlew sonar -Dsonar.projectKey={sonar_key} -Dsonar.host.url={sonar_url}"
    return None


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


def detect(kind, root):
    if kind == "project_name":
        return root.name
    if kind == "sonar_project_key":
        return _sonar_key(root)
    if kind in ("sonar_scanner", "sonar_scanner_token"):
        return _sonar_scanner(root)
    if kind == "dev_url":
        return _dev_url(root)
    return None


# ── a conventions.md sorai ──────────────────────────────────────────────────────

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
    """A pluginok `conventions.md`-sorai: a meglévő sor cseréje, vagy új sor a szakasz végén;
    ha nincs `conventions.md`, a félkész (`Setup state: plugins-only`) alak. A változott sorok
    címkéi."""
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
        # ugyanaz az érték (a mutatók listája): a sor érintetlen marad, a magyarázó farkával együtt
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
        # a fájl vége az eredeti marad (a `split` / `join` pár ugyanazt adja vissza)
        path.write_text("\n".join(rows), encoding="utf-8")
    return [ui(CONV_LINE_KEYS[k]) for k in changed]


# ── a példány építése ───────────────────────────────────────────────────────────

def targets(q):
    """A kérdés cél-kulcsai (a `sets`-es kérdésé a beállított kulcsok)."""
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
    """Egy készülő (vagy átírt) példány: a config, a szétágazás ága, a válaszok."""

    def __init__(self, code, cfg, spec=None, fanout=None, name=None, conv=None, existing_instructions=None):
        self.code = code
        self.cfg = json.loads(json.dumps(cfg))      # mély másolat: a beágyazott alapértékek ne legyenek közösek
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
        """Az `instructions.md` szövege a sablonból (a fejlesztő mondataival), vagy None."""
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


# ── a kérdezés ──────────────────────────────────────────────────────────────────

class Asker:
    """Egy `setup` / `update` kérdezése: a válaszfájl, a `--yes`, különben a TTY; a hiányzók listája."""

    def __init__(self, code, text, answers, mode, root):
        self.code, self.text, self.answers, self.mode, self.root = code, text, answers, mode, root
        self.tty = _tty()
        self.missing = []
        self.identifier = None
        self.ident_default = None
        self.model = False          # a modell hívható-e (`--no-model` / `ALESPEC_NO_MODEL` nélkül)
        self.suggested = {}         # M10: a szabad szöveges kérésből javasolt válaszok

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
        if q["type"] == "enum":
            for n, c in enumerate(q["choices"], 1):
                mark = " *" if c == default else ""
                shown_c = c or '""'
                print(f"    {n}) {shown_c} — {(t.get('choices') or {}).get(c, c)}{mark}")
        elif q["type"] == "points" and q.get("recommend"):
            print("    " + ui("plc_points_recommend", points=", ".join(q["recommend"])))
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
            return value

    def resolve(self, q, default, spec=None, label=None, prefix="", advanced=False):
        """A kérdés értéke: a válaszfájlból, `--yes`-szel / haladónál az alapérték, TTY-n kérdezve;
        különben a hiányzók listájára kerül (az alapértékkel)."""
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
        if self.answers.yes or (advanced and not self.tty) or (self.answers.given and advanced) \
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


    # ── a modell (M8, M9) ──

    def model_task(self, sentences, d):
        """M8: az `instructions.md` *Task* része a fejlesztő mondataiból (angolul); tartalék: a
        mondatok szó szerint a sablonba."""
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

    def model_tools(self, d):
        """M9: a `server` eszközei a munkamenetből — a kérdés alapértéke; tartalék: kézi lista."""
        server = d.lookup("server")
        if not self.model or not server:
            return None
        agent, sees = agent_call.sees_project_mcp(self.root)
        if agent and not sees:
            print("  " + ui("plc_m9_no_mcp", agent=agent, server=server))
            return None
        tools = agent_call.call("tools", M9_PROMPT.format(server=server, out="{out}"),
                                lambda text: _parse_tools(text, server), self.root)
        if tools is None:
            print("  " + ui("plc_m9_fallback", server=server))
            return None
        print("  " + ui("plc_m9_proposal", server=server, tools=", ".join(tools)))
        return tools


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
        if t.startswith("mcp__") and t.count("__") >= 2:      # a Claude Code alakja: mcp__<szerver>__<eszköz>
            t = t.split("__", 2)[2]
        if t not in out:
            out.append(t)
    return out


def _parse_answers(text, questions, extra):
    """M10: a javasolt válaszok — csak a séma kérdései (és a szétágazás, az azonosító), mindegyik a
    kérdés típusa szerint mérve."""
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
    """Az ajánlott titok-azonosító: a példány sajátja (`update`), a kód egy meglévő példányáé, a
    séma `identifier`-e, vagy a kód neve."""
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
    if "default" in q:
        return q["default"]
    if q.get("detect"):
        found = detect(q["detect"], root)
        if found is not None and (_empty(cur) or q["detect"] in ("sonar_scanner", "sonar_scanner_token")):
            return found
    return cur


def interview(asker, drafts, only_keys=None):
    """A séma kérdései a példányokra, a sorrendjükben. `only_keys`: csak ezek (`update --set`)."""
    code, root = asker.code, asker.root
    questions = code.setup["questions"]
    advanced = [q for q in questions if q.get("advanced")]
    want_advanced = None
    for q in questions:
        if only_keys is not None and q["id"] not in only_keys:
            continue
        here = list(drafts) if only_keys is not None else [d for d in drafts if not d.is_fixed(q) and d.when_ok(q)]
        if not here:
            continue
        is_adv = bool(q.get("advanced")) and only_keys is None
        if is_adv and asker.tty and not asker.answers.yes and not asker.answers.given:
            if want_advanced is None:
                want_advanced = _ask_advanced(len(advanced))
            if not want_advanced:
                continue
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
                found_tools = asker.model_tools(d0)
                if found_tools:
                    default = found_tools
            value = asker.resolve(q, default, spec=spec, label=label, prefix=prefix, advanced=is_adv)
            if q.get("model") == "instructions" and value is not KEEP:
                value = asker.model_task(value, d0)
            for d in group:
                d.apply(q, value)


def _ask_advanced(n):
    try:
        raw = input(f"\n{ui('plc_advanced_ask', n=n)} ").strip().lower()
    except EOFError:
        return False
    return raw in YES


# ── a parancsok ─────────────────────────────────────────────────────────────────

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
        return pl.validate_code(code.dir, setup=True)
    except pl.PluginError as e:
        raise Stop(str(e))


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
    """A példányok és a `conventions.md` sorai a lemezre; a `conventions.md` változott sorai."""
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
    """{titok-név: [más, meglévő példányok]} — a közös név szándékos (ugyanaz a fiók), vagy ütközés."""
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


def cmd_setup(args):
    ap = _parser("setup")
    ap.add_argument("code")
    ap.add_argument("request", nargs="?", help=ui("plc_h_request"))
    ap.add_argument("--name", help=ui("plc_h_name"))
    _answer_flags(ap)
    a = ap.parse_args(args)
    root = _root()
    code = _load_code(a.code, root)
    schema = code.setup
    text = pl.setup_text(code.dir, lang())
    answers = Answers(a.answers, a.set, a.yes)
    asker = Asker(code, text, answers, "setup", root)
    asker.model = not a.no_model and not agent_call.disabled()
    fan = schema.get("fanout")
    if a.request:
        asker.suggested = _model_answers(asker, a.request, fan) or {}
    specs = [{"name": code.name, "set": {}}]
    choice = None
    if fan:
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
        specs = fan["instances"].get(choice)
        if specs is None:
            seen, specs = set(), []
            for c in fan["choices"]:
                for s in fan["instances"].get(c) or []:
                    if s["name"] not in seen:
                        seen.add(s["name"])
                        specs.append(s)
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
    rc = 0 if a.no_check else _check([d.name for d in drafts], root)
    _next_steps(drafts, root)
    return rc


def _model_answers(asker, request, fan):
    """M10: a szabad szöveges kérésből a séma válaszai (a modell javaslata); tartalék: a kérdések
    egyenként (`None`)."""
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


def _next_steps(drafts, root):
    print()
    print(ui("plc_next", entry=cli.entry(), cmd=f"{command_prefix()}as-project-setup"))


def cmd_update(args):
    ap = _parser("update")
    ap.add_argument("instance")
    _answer_flags(ap)
    a = ap.parse_args(args)
    root = _root()
    folder = _instance_dir(a.instance, root)
    cfg = _read_cfg(folder)
    if cfg is None or not isinstance(cfg.get("plugin"), str):
        raise Stop(ui("plc_cfg_bad", path=(folder / pl.CONFIG_NAME).relative_to(root).as_posix()))
    code = _load_code(cfg["plugin"], root)
    schema = code.setup
    text = pl.setup_text(code.dir, lang())
    answers = Answers(a.answers, a.set, a.yes)
    base = pl.INSTANCE_RE.match(folder.name).group(2) if pl.INSTANCE_RE.match(folder.name) else folder.name
    fan = schema.get("fanout")
    spec, fanout = None, None
    if fan:
        for c in fan["choices"]:
            for s in fan["instances"].get(c) or []:
                if s["name"] == base:
                    spec = s
    allowed = {q["id"] for q in schema["questions"]}
    answers.check_keys(allowed, {base})
    instructions = folder / INSTRUCTIONS
    d = Draft(code, cfg, None, fanout, folder.name, conventions_values(root))
    if spec:
        d.fixed = set(spec.get("set") or {})
    if instructions.is_file():
        d.existing_instructions = instructions.read_text(encoding="utf-8")
    asker = Asker(code, text, answers, "update", root)
    asker.model = not a.no_model and not agent_call.disabled()
    asker.ident_default = _ident_recommend(code, root, own=cfg)
    only = None
    if a.set and not a.answers:
        only = {k.split("=", 1)[0].strip() for k in a.set} - {"identifier"}
        if answers.identifier is not None:
            only |= {q["id"] for q in schema["questions"] if q["type"] == "secret-name"}
        answers.yes = True
        asker.tty = False
    print(ui("plc_update_head", name=folder.name, code=code.name))
    interview(asker, [d], only_keys=only)
    _fail_missing(asker)
    used = _shared_names([d], root)
    conv_lines = _write([d], root)
    _summary([d], conv_lines, root, used)
    return 0 if a.no_check else _check([d.name], root)


def cmd_list(args):
    return cli.run_script("plugin_loader.py", ["list", *args])


def cmd_check(args):
    ap = _parser("check")
    ap.add_argument("instance", nargs="?")
    ap.add_argument("--all", action="store_true")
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
    _instance_dir(a.instance, root)
    return cli.run_script("plugin-run.py", ["--check", a.instance], root)


def _toggle(args, on):
    ap = _parser("enable" if on else "disable")
    ap.add_argument("instance")
    a = ap.parse_args(args)
    root = _root()
    folder = _instance_dir(a.instance, root)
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
    print(ui("plc_renamed", old=folder.name, new=full))
    return 0


def cmd_delete(args):
    ap = _parser("delete")
    ap.add_argument("instance")
    ap.add_argument("--yes", action="store_true", help=ui("plc_h_yes"))
    a = ap.parse_args(args)
    root = _root()
    folder = _instance_dir(a.instance, root)
    mine = secret_names(_read_cfg(folder) or {})
    others = set()
    for d in sorted(_plugins_dir(root).iterdir()):
        if d.is_dir() and d != folder:
            others |= secret_names(_read_cfg(d) or {})
    orphans = sorted(mine - others)
    if not a.yes:
        if not _tty():
            raise Stop(ui("plc_confirm_needed", name=folder.name))
        try:
            raw = input(ui("plc_confirm_delete", name=folder.name) + " ").strip().lower()
        except EOFError:
            raw = ""
        if raw not in YES:
            print(ui("plc_not_deleted", name=folder.name))
            return 0
    shutil.rmtree(folder)
    print(ui("plc_deleted", name=folder.name))
    if orphans:
        print(ui("plc_orphans", names=", ".join(orphans), path=".alespec-secrets/local.env"))
    return 0


SUBCOMMANDS = {
    "list": (cmd_list, "plc_usage_list"),
    "setup": (cmd_setup, "plc_usage_setup"),
    "update": (cmd_update, "plc_usage_update"),
    "check": (cmd_check, "plc_usage_check"),
    "enable": (lambda a: _toggle(a, True), "plc_usage_enable"),
    "disable": (lambda a: _toggle(a, False), "plc_usage_disable"),
    "rename": (cmd_rename, "plc_usage_rename"),
    "delete": (cmd_delete, "plc_usage_delete"),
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
        return SUBCOMMANDS[sub][0](rest) or 0
    except Stop as e:
        sys.stdout.flush()
        print(f"✗ {e}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print(file=sys.stderr)
        print(ui("plc_aborted"), file=sys.stderr)
        return 2
