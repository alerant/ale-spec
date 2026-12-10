"""The installers on old shells: the stock bash of macOS (3.2) and Windows PowerShell 5.1.

Neither can be run on the test machine the way it runs for the user (5.1 exists only on
Windows), so T0 measures the source:

- `install.sh` and `install-plugin.sh`: no bash 4 element in them (lowercasing / uppercasing
  expansion, `read -i`, `mapfile`, `declare -A` …) — the real run is `T1/bash32/*`;
- every `.ps1` file of the product is ASCII or starts with a UTF-8 BOM: 5.1 reads a file without
  a BOM in the system's ANSI code page, and the non-ASCII characters get garbled;
- no PowerShell 7 syntax in them (`??`, `?.`, `&&` / `||` chain, `-Parallel`,
  `-AsHashtable` …);
- a simulation of 5.1's read path: the file decoded the way 5.1 would read it (with a BOM
  UTF-8, without one cp1252) is identical, character for character, to the intended UTF-8 text.
  `T1p/ps51-read` also parses the simulated text with the `pwsh` parser.
"""

import re
import subprocess

from .config import ROOT

BOM = b"\xef\xbb\xbf"

BASH4 = [
    (re.compile(r"\$\{[A-Za-z_][A-Za-z0-9_]*(?:\[[^]]*\])?(,,?|\^\^?)\}"), "lowercasing / uppercasing expansion (bash 4)"),
    (re.compile(r"\bread\b[^\n;|&]*\s-[a-zA-Z]*i\b"), "`read -i` (bash 4)"),
    (re.compile(r"\b(?:mapfile|readarray)\b"), "`mapfile` / `readarray` (bash 4)"),
    (re.compile(r"\bdeclare\s+-[a-zA-Z]*A"), "`declare -A` (bash 4)"),
    (re.compile(r"&>>|\|&"), "`&>>` / `|&` (bash 4)"),
    (re.compile(r"\$\{[A-Za-z_][A-Za-z0-9_]*@[QEPAa]\}"), "`${var@…}` (bash 4.4)"),
]

PS7 = [
    (re.compile(r"\?\?=?"), "`??` / `??=` (PowerShell 7)"),
    (re.compile(r"\}\?\.|\)\?\.|\w\?\.\w|\?\["), "`?.` / `?[` (PowerShell 7)"),
    (re.compile(r"&&|\|\|"), "`&&` / `||` chain (PowerShell 7)"),
    (re.compile(r"-Parallel\b", re.I), "`-Parallel` (PowerShell 7)"),
    (re.compile(r"-AsHashtable\b", re.I), "`-AsHashtable` (PowerShell 6+)"),
    (re.compile(r"-AsByteStream\b", re.I), "`-AsByteStream` (PowerShell 6+)"),
    (re.compile(r"\$PSStyle\b", re.I), "`$PSStyle` (PowerShell 7.2)"),
]


def product_ps1():
    out = subprocess.run(["git", "ls-files", "*.ps1"], cwd=ROOT, capture_output=True, text=True).stdout
    return [ROOT / p for p in out.split() if not p.startswith("tests/")]


def _code_only_sh(text):
    """Without the comment lines (a `#` at the start of the line)."""
    return "\n".join("" if l.lstrip().startswith("#") else l for l in text.splitlines())


def _code_only_ps(text):
    """Without the comments and the contents of strings — an `&&` inside a string is not syntax."""
    text = re.sub(r"<#.*?#>", "", text, flags=re.S)
    text = re.sub(r'@"\r?\n.*?\r?\n"@', '""', text, flags=re.S)
    text = re.sub(r"@'\r?\n.*?\r?\n'@", "''", text, flags=re.S)
    out = []
    for line in text.splitlines():
        res, i, q = [], 0, None
        while i < len(line):
            c = line[i]
            if q:
                if c == "`" and q == '"':
                    i += 2
                    continue
                if c == q:
                    if i + 1 < len(line) and line[i + 1] == q:
                        i += 2
                        continue
                    q = None
                    res.append(c)
                i += 1
                continue
            if c == "#":
                break
            if c in "\"'":
                q = c
            res.append(c)
            i += 1
        out.append("".join(res))
    return "\n".join(out)


def check_bash(path):
    text = _code_only_sh(path.read_text(encoding="utf-8"))
    problems = []
    for n, line in enumerate(text.splitlines(), 1):
        for rx, label in BASH4:
            if rx.search(line):
                problems.append(f"{path.name}:{n}: {label}: {line.strip()[:80]}")
    return problems


def ps51_text(data):
    """The file's text the way Windows PowerShell 5.1 reads it."""
    if data.startswith(BOM):
        return data[len(BOM):].decode("utf-8")
    return data.decode("cp1252", errors="replace")


def check_ps1(path):
    data = path.read_bytes()
    problems = []
    if not data.startswith(BOM) and not data.isascii():
        problems.append(f"{path.name}: not ASCII, and no UTF-8 BOM — Windows PowerShell 5.1 "
                        f"reads it in the ANSI code page")
    intended = data.removeprefix(BOM).decode("utf-8")
    if ps51_text(data) != intended:
        bad = next(i for i, (a, b) in enumerate(zip(ps51_text(data), intended)) if a != b)
        problems.append(f"{path.name}: on the 5.1 read path the text gets garbled "
                        f"(the first difference is on line {intended[:bad].count(chr(10)) + 1})")
    code = _code_only_ps(intended)
    for n, line in enumerate(code.splitlines(), 1):
        for rx, label in PS7:
            if rx.search(line):
                problems.append(f"{path.name}:{n}: {label}: {line.strip()[:80]}")
    return problems


def check():
    problems = check_bash(ROOT / "install.sh") + check_bash(ROOT / "install-plugin.sh")
    for p in product_ps1():
        problems += check_ps1(p)
    return problems
