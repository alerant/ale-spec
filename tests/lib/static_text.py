"""A telepített scriptek üzeneteinek nyelve — statikus ellenőrzés (T0).

A scriptek minden felhasználónak szóló kiírása a nyelvi tábla `ui` részéből jön
(`lang_keys.ui`, a `.sh` belépőkben `ui_text <kulcs> '<magyar tartalék>'`), így egy
angol projektben angolul szólnak. A kapu két dolgot mér:

1. **kiíró hívásban nincs a táblán kívüli ékezetes szöveg** — Pythonban a `print`,
   `SystemExit`, `sys.exit`, `parser.error`, az argparse súgói, a kapuk saját kiíró
   segédjei (`add`, `bad`, `info` …) és a curses-kiírás argumentumai; shellben az
   `echo`/`printf`/`warn`/`log`/`step`/`ce_fail`/`notify` sorai. A megjegyzés és a kód
   nem számít; a `ui_text` tartalék-szövege nem hiba, ha szó szerint egyezik a tábla `hu`
   értékével;
2. **minden hivatkozott `ui` kulcs megvan mindkét nyelvi szeletben** — egy hiányzó kulcs
   futáskor `[ui:<kulcs>]` jelölőt írna.
"""

import ast
import json
import re
from pathlib import Path

from .config import ROOT

ACCENT = re.compile(r"[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]")
# Ékezet nélküli, gyakori magyar szavak — az ékezetes szűrő mellé (egy `"igen"`/`"nem"`
# vagy egy `BUKOTT` ékezet nélkül is magyar kiírás)
HU_WORDS = re.compile(r"\b(igen|nem|nincs|hiba|HIBA|BUKOTT|mappa|ciklus|futtasd|megadva|ismeri)\b")


def hungarian(text):
    return bool(ACCENT.search(text) or HU_WORDS.search(text))

# A karbantartói eszközök nem települnek (`install-helper.py` `copy_helper_scripts`).
NOT_INSTALLED = {"install-helper.py", "lang-parity-check.py", "docs-tree-check.py",
                 "product-text-check.py", "init-project.sh"}

# Indokolt kivételek: (fájl, a sor egy jellemző részlete, indok).
EXEMPT = [
    ("lang_keys.py", None,
     "a nyelvi tábla betöltője: a saját hibái akkor jönnek, amikor a tábla nem használható — "
     "ilyenkor a betöltött szelet nyelvén, ennek híján mindkét nyelven ír"),
    ("secrets-check.py", "privát kulcs követett fájlban",
     "a `lang_keys` importjának hibaágán (a tábla nem érhető el) kétnyelvű tartalék"),
    ("ci-run-review-merge.sh", "no_err_prefix() {",
     "egy script hibaüzenetének előtagját vágja le — mindkét nyelv szavát ismeri (nem kiírás)"),
    ("ci-run-review-merge.sh", "grep -E 'HIBA|ERROR'",
     "a `run-tests.py` hibasorát szűri — mindkét nyelv szavát ismeri (nem kiírás)"),
]

OUTPUT_NAMES = {"print", "die", "fail", "report", "warn", "_warn", "err", "_err", "log",
                "emit", "eprint", "_die", "_fail", "bail", "SystemExit", "ArgumentTypeError",
                "input", "exit"}
OUTPUT_ATTRS = {"add", "suggest", "note", "ok", "info", "bad", "error", "warn", "warning",
                "fail", "addstr", "write"}
ARGPARSE = {"add_argument", "add_parser", "ArgumentParser", "add_argument_group",
            "add_mutually_exclusive_group", "add_subparsers"}
ARGPARSE_KW = {"help", "description", "epilog", "metavar", "title", "usage"}
SH_OUTPUT = re.compile(r"\b(echo|printf|warn|log|step|error|ce_fail|notify|require_env)\b")
# `ui_text <kulcs> '<tartalék>'` (több soros is lehet) vagy `ui_text <kulcs> "<tartalék>"` —
# a kettős idézőjeles tartalék már a behelyettesített értékeket viseli, ezért csak a kulcs
# létezését nézzük
SH_UI_SQ = re.compile(r"ui_text\s+([a-z0-9_]+)\s+'((?:[^']|'\\'')*)'", re.DOTALL)
SH_UI_DQ = re.compile(r'ui_text\s+([a-z0-9_]+)\s+"((?:[^"\\]|\\.)*)"', re.DOTALL)
PY_UI_KEY = re.compile(r"""\bui\(\s*["']([a-z0-9_]+)["']\s*[,)]""")


def installed_scripts():
    out = []
    for p in sorted((ROOT / "prompts" / "scripts").iterdir()):
        if p.suffix in (".py", ".sh") and p.name not in NOT_INSTALLED:
            out.append(p)
    out += sorted((ROOT / "prompts" / "ci").glob("*.sh"))
    out += sorted((ROOT / "prompts" / "plugins").glob("*/*/hooks/*.py"))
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
    """A node alatti szöveg-literálok, a beágyazott `ui(`/`doc(` hívások KULCS-argumentuma
    nélkül (a `ui` többi argumentuma — tartalék, kitöltő értékek — viszont számít)."""
    out = []
    stack = [node]
    while stack:
        n = stack.pop()
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("ui", "doc"):
            rest = n.args[1:] if n.func.id == "ui" else []
            if n.func.id == "ui" and len(n.args) > 1:
                rest = []           # a `_default` tartalék: a táblával veti össze a hívó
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
                problems.append(f"{path.relative_to(ROOT)}:{s.lineno}: ékezetes szöveg kiíró "
                                f"hívásban, a nyelvi táblán kívül: {s.value[:70]!r}")
    # a `ui("…", "<tartalék>")` tartaléka egyezzen a tábla `hu` értékével
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "ui" \
                and len(node.args) > 1 and isinstance(node.args[0], ast.Constant) \
                and isinstance(node.args[1], ast.Constant) and isinstance(node.args[1].value, str):
            key, fallback = node.args[0].value, node.args[1].value
            if ACCENT.search(fallback) and tables.get("hu", {}).get(key) not in (None, fallback):
                problems.append(f"{path.relative_to(ROOT)}:{node.lineno}: a `{key}` tartaléka eltér "
                                f"a tábla `hu` értékétől")
    for key in sorted(set(PY_UI_KEY.findall(src))):
        for lang, tab in tables.items():
            if key not in tab:
                problems.append(f"{path.relative_to(ROOT)}: a `ui(\"{key}\")` kulcs nincs a "
                                f"status-keys.json `{lang}` szeletében")


def check_shell(path, tables, problems):
    text = path.read_text(encoding="utf-8")

    def lineno(pos):
        return text.count("\n", 0, pos) + 1

    for rx, exact in ((SH_UI_SQ, True), (SH_UI_DQ, False)):
        for m in rx.finditer(text):
            key, fallback = m.group(1), m.group(2).replace("'\\''", "'")
            for lang, tab in tables.items():
                if key not in tab:
                    problems.append(f"{path.relative_to(ROOT)}:{lineno(m.start())}: a `{key}` kulcs "
                                    f"nincs a status-keys.json `{lang}` szeletében")
            if exact and tables.get("hu", {}).get(key) not in (None, fallback):
                problems.append(f"{path.relative_to(ROOT)}:{lineno(m.start())}: a `{key}` tartaléka "
                                f"eltér a tábla `hu` értékétől")
    # a `ui_text` szakaszok nélkül (a sorszámok megmaradnak)
    blanked = SH_UI_DQ.sub(lambda m: "\n" * m.group(0).count("\n"),
                           SH_UI_SQ.sub(lambda m: "\n" * m.group(0).count("\n"), text))
    for n, line in enumerate(blanked.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("#"):
            continue
        if SH_OUTPUT.search(line) and hungarian(line) and not _exempt(path, line):
            problems.append(f"{path.relative_to(ROOT)}:{n}: ékezetes szöveg kiíró sorban, "
                            f"a `ui_text`-en kívül: {stripped[:70]!r}")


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
