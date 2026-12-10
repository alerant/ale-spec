"""The language of the installed scripts' messages — a static check (T0).

Every user-facing output of the scripts comes from the `ui` part of the language table
(`lang_keys.ui`, in the `.sh` entry points `ui_text <key> '<Hungarian fallback>'`), so in an
English project they speak English. The gate measures two things:

1. **no accented text outside the table in an output call** — in Python the arguments of
   `print`, `SystemExit`, `sys.exit`, `parser.error`, the argparse help texts, the gates' own
   output helpers (`add`, `bad`, `info` …) and curses output; in shell the `echo`/`printf`/
   `warn`/`log`/`step`/`ce_fail` lines. Comments and code do not count; the fallback text of
   `ui_text` is not an error if it matches the table's `hu` value word for word;
2. **every referenced `ui` key exists in both language slices** — a missing key would print an
   `[ui:<key>]` marker at run time.
"""

import ast
import json
import re
from pathlib import Path

from .config import ROOT

ACCENT = re.compile(r"[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]")
# Common Hungarian words without accents — next to the accent filter (an `"igen"`/`"nem"`
# or a `BUKOTT` is Hungarian output even without an accent)
HU_WORDS = re.compile(r"\b(igen|nem|nincs|hiba|HIBA|BUKOTT|mappa|ciklus|futtasd|megadva|ismeri)\b")


def hungarian(text):
    return bool(ACCENT.search(text) or HU_WORDS.search(text))

# The maintainer tools are not installed (`install-helper.py` `copy_helper_scripts`).
NOT_INSTALLED = {"install-helper.py", "lang-parity-check.py", "docs-tree-check.py",
                 "product-text-check.py", "init-project.sh"}

# Justified exceptions: (file, a characteristic part of the line, reason).
EXEMPT = [
    ("lang_keys.py", None,
     "the language table's loader: its own errors come when the table is unusable — "
     "then it writes in the language of the loaded slice, failing that in both languages"),
    ("secrets-check.py", "privát kulcs követett fájlban",
     "on the error branch of the `lang_keys` import (the table is unavailable) a bilingual fallback"),
    ("ci-run-review-merge.sh", "no_err_prefix() {",
     "cuts the prefix off a script's error message — knows the word of both languages (not output)"),
    ("ci-run-review-merge.sh", "grep -E 'HIBA|ERROR'",
     "filters the error line of `run-tests.py` — knows the word of both languages (not output)"),
]

OUTPUT_NAMES = {"print", "die", "fail", "report", "warn", "_warn", "err", "_err", "log",
                "emit", "eprint", "_die", "_fail", "bail", "SystemExit", "ArgumentTypeError",
                "input", "exit"}
OUTPUT_ATTRS = {"add", "suggest", "note", "ok", "info", "bad", "error", "warn", "warning",
                "fail", "addstr", "write"}
ARGPARSE = {"add_argument", "add_parser", "ArgumentParser", "add_argument_group",
            "add_mutually_exclusive_group", "add_subparsers"}
ARGPARSE_KW = {"help", "description", "epilog", "metavar", "title", "usage"}
SH_OUTPUT = re.compile(r"\b(echo|printf|warn|log|step|error|ce_fail|require_env)\b")
# `ui_text <key> '<fallback>'` (may span several lines) or `ui_text <key> "<fallback>"` —
# the double-quoted fallback already carries the substituted values, so we only check that the
# key exists
SH_UI_SQ = re.compile(r"ui_text\s+([a-z0-9_]+)\s+'((?:[^']|'\\'')*)'", re.DOTALL)
SH_UI_DQ = re.compile(r'ui_text\s+([a-z0-9_]+)\s+"((?:[^"\\]|\\.)*)"', re.DOTALL)
PY_UI_KEY = re.compile(r"""\bui\(\s*["']([a-z0-9_]+)["']\s*[,)]""")


def installed_scripts():
    out = []
    for p in sorted((ROOT / "prompts" / "scripts").iterdir()):
        if p.suffix in (".py", ".sh") and p.name not in NOT_INSTALLED:
            out.append(p)
    out += sorted((ROOT / "prompts" / "ci").glob("*.sh"))
    out += sorted((ROOT / "prompts" / "plugins").glob("*/*.py"))
    return out


def ui_tables():
    data = json.loads((ROOT / "prompts" / "lang" / "status-keys.json").read_text(encoding="utf-8"))
    return {lang: data[lang].get("ui", {}) for lang in data}


def _exempt(path, line_text):
    for name, part, _why in EXEMPT:
        if path.name == name and (part is None or (part and part in line_text)):
            return True
    return False


def _strings_in(node):
    """The string literals under the node, without the KEY argument of nested `ui(`/`doc(` calls
    (the other arguments of `ui` — fallback, fill-in values — do count)."""
    out = []
    stack = [node]
    while stack:
        n = stack.pop()
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("ui", "doc"):
            rest = n.args[1:] if n.func.id == "ui" else []
            if n.func.id == "ui" and len(n.args) > 1:
                rest = []           # the `_default` fallback: the caller compares it with the table
            stack.extend(rest)
            stack.extend(k.value for k in n.keywords if k.arg != "_default")
            continue
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            out.append(n)
            continue
        stack.extend(ast.iter_child_nodes(n))
    return out


def _output_call(node):
    f = node.func
    if isinstance(f, ast.Name):
        return f.id in OUTPUT_NAMES or f.id in ARGPARSE
    if isinstance(f, ast.Attribute):
        if f.attr == "write":
            v = f.value
            return isinstance(v, ast.Attribute) and v.attr in ("stderr", "stdout")
        if f.attr == "exit":
            return isinstance(f.value, ast.Name) and f.value.id == "sys"
        return f.attr in OUTPUT_ATTRS or f.attr in ARGPARSE
    return False


def check_python(path, tables, problems):
    src = path.read_text(encoding="utf-8")
    lines = src.splitlines()
    tree = ast.parse(src)
    seen = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not _output_call(node):
            continue
        f = node.func
        name = f.attr if isinstance(f, ast.Attribute) else f.id
        if name in ARGPARSE:
            parts = [k.value for k in node.keywords if k.arg in ARGPARSE_KW]
        else:
            parts = list(node.args) + [k.value for k in node.keywords
                                       if k.arg not in ("file", "end", "sep", "flush")]
        for part in parts:
            for s in _strings_in(part):
                if id(s) in seen or not hungarian(s.value):
                    continue
                seen.add(id(s))
                line = lines[s.lineno - 1] if s.lineno - 1 < len(lines) else ""
                if _exempt(path, line):
                    continue
                problems.append(f"{path.relative_to(ROOT)}:{s.lineno}: accented text in an output "
                                f"call, outside the language table: {s.value[:70]!r}")
    # the fallback of `ui("…", "<fallback>")` must match the table's `hu` value
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "ui" \
                and len(node.args) > 1 and isinstance(node.args[0], ast.Constant) \
                and isinstance(node.args[1], ast.Constant) and isinstance(node.args[1].value, str):
            key, fallback = node.args[0].value, node.args[1].value
            if ACCENT.search(fallback) and tables.get("hu", {}).get(key) not in (None, fallback):
                problems.append(f"{path.relative_to(ROOT)}:{node.lineno}: the fallback of `{key}` differs "
                                f"from the table's `hu` value")
    for key in sorted(set(PY_UI_KEY.findall(src))):
        for lang, tab in tables.items():
            if key not in tab:
                problems.append(f"{path.relative_to(ROOT)}: the `ui(\"{key}\")` key is not in the "
                                f"`{lang}` slice of status-keys.json")


def check_shell(path, tables, problems):
    text = path.read_text(encoding="utf-8")

    def lineno(pos):
        return text.count("\n", 0, pos) + 1

    for rx, exact in ((SH_UI_SQ, True), (SH_UI_DQ, False)):
        for m in rx.finditer(text):
            key, fallback = m.group(1), m.group(2).replace("'\\''", "'")
            for lang, tab in tables.items():
                if key not in tab:
                    problems.append(f"{path.relative_to(ROOT)}:{lineno(m.start())}: the `{key}` key "
                                    f"is not in the `{lang}` slice of status-keys.json")
            if exact and tables.get("hu", {}).get(key) not in (None, fallback):
                problems.append(f"{path.relative_to(ROOT)}:{lineno(m.start())}: the fallback of `{key}` "
                                f"differs from the table's `hu` value")
    # without the `ui_text` sections (the line numbers are kept)
    blanked = SH_UI_DQ.sub(lambda m: "\n" * m.group(0).count("\n"),
                           SH_UI_SQ.sub(lambda m: "\n" * m.group(0).count("\n"), text))
    for n, line in enumerate(blanked.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("#"):
            continue
        if SH_OUTPUT.search(line) and hungarian(line) and not _exempt(path, line):
            problems.append(f"{path.relative_to(ROOT)}:{n}: accented text in an output line, "
                            f"outside `ui_text`: {stripped[:70]!r}")


def check(paths=None):
    tables = ui_tables()
    problems = []
    for p in (paths or installed_scripts()):
        if p.suffix == ".py":
            check_python(p, tables, problems)
        elif p.suffix == ".sh":
            check_shell(p, tables, problems)
    return problems


if __name__ == "__main__":
    import sys
    found = check([Path(a).resolve() for a in sys.argv[1:]] or None)
    print("\n".join(found) or "OK")
    sys.exit(1 if found else 0)
