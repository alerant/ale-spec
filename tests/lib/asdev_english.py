"""The asdev tooling and the framework's own tests are written in English — static check (T0, `L38-D24`).

`T0/static/asdev-english` measures the developer tooling (`improvements/scripts/improvement-gate.py`,
`improvement-status.py`, `improvements/install.sh`) and the framework test suite (`tests/run-framework-test.py`,
`tests/script_calls.py`, `tests/tools/*`, `tests/lib/*.py`, the bats and Pester files):

- **Python:** a comment or a docstring holds no Hungarian letter outside a quoted span — a product term may be quoted
  in an English sentence (`` `Munkakönyvtár` ``, „…”, "…"), because the tests compare against the product's Hungarian
  output and the round files use Hungarian vocabulary. String literals are not measured: they carry the Hungarian
  product data (expected output, fixture text) and the Hungarian round vocabulary the gate reads (status names,
  section titles), and a literal cannot be told apart from a message by syntax alone. The runner output was
  translated by hand; this guard keeps the prose from drifting back.
- **Shell, bats, Pester:** a comment line, a bats `@test` name and a Pester `Describe` / `Context` / `It` name hold no
  Hungarian letter outside a quoted span.

Not measured, by decision: the product's scripts (`prompts/scripts/`), the round files (written in the User's
language), the Hungarian product data (`tests/answers/*.hu.md`, `tests/t0-data/`), the docs with a Hungarian pair.
"""

import ast
import io
import re
import tokenize

from .config import ROOT

ACCENT = re.compile(r"[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]")
# a quoted span may hold a product term: backticks, Hungarian „…”, “…”, "…", '…' (a backtick span may wrap a line)
QUOTED = re.compile(r"`[^`]*`|„[^”]*”|“[^”]*”|\"[^\"\n]*\"|'[^'\n]*'")

PYTHON = ["improvements/scripts/improvement-gate.py", "improvements/scripts/improvement-status.py",
          "tests/run-framework-test.py", "tests/script_calls.py", "tests/bats/fake_plugin.py",
          "tests/tools/gh", "tests/tools/glab"]
SHELL = ["improvements/install.sh", "tests/bats/helpers.bash"]
NAME_LINE = re.compile(r"^(?:#|@test\s|(?:Describe|Context|It)\s)")


def _hungarian(text):
    return bool(ACCENT.search(QUOTED.sub("", text)))


def python_findings(path):
    src = path.read_text(encoding="utf-8")
    out = []
    for tok in tokenize.generate_tokens(io.StringIO(src).readline):
        if tok.type == tokenize.COMMENT and _hungarian(tok.string):
            out.append(f"{path.relative_to(ROOT)}:{tok.start[0]}: comment: {tok.string.strip()[:100]}")
    for node in ast.walk(ast.parse(src)):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            doc = ast.get_docstring(node, clean=False)
            if doc and _hungarian(doc):
                line = next(l for l in QUOTED.sub("", doc).splitlines() if ACCENT.search(l))
                out.append(f"{path.relative_to(ROOT)}:{node.body[0].lineno}: docstring: {line.strip()[:100]}")
    return out


def text_findings(path):
    out = []
    for no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        s = line.strip()
        if NAME_LINE.match(s) and _hungarian(s):
            out.append(f"{path.relative_to(ROOT)}:{no}: {s[:100]}")
    return out


def findings():
    py = [ROOT / p for p in PYTHON] + sorted((ROOT / "tests" / "lib").glob("*.py"))
    text = ([ROOT / p for p in SHELL] + sorted((ROOT / "tests" / "bats").glob("*.bats"))
            + sorted((ROOT / "tests" / "pester").glob("*.ps1")))
    out = []
    for p in py:
        out += python_findings(p)
    for p in text:
        out += text_findings(p)
    return out
