"""A telepítők régi shelleken: a macOS gyári bash-e (3.2) és a Windows PowerShell 5.1.

Egyik sem futtatható a tesztgépen úgy, ahogy a felhasználónál fut (a 5.1 csak Windowson
létezik), ezért a T0 a forrást méri:

- `install.sh` és `install-plugin.sh`: nincs bennük bash 4-es elem (kisbetűsítő / nagybetűsítő kifejtés,
  `read -i`, `mapfile`, `declare -A` …) — a valódi futást a `T1/bash32/*` adja;
- a termék minden `.ps1` fájlja ASCII vagy UTF-8 BOM-mal kezdődik: a 5.1 a BOM nélküli
  fájlt a rendszer ANSI-kódlapján olvassa, és a nem ASCII karakterek elcsúsznak;
- nincs benne PowerShell 7-es szintaxis (`??`, `?.`, `&&` / `||` lánc, `-Parallel`,
  `-AsHashtable` …);
- a 5.1 olvasási útjának szimulációja: a fájl úgy dekódolva, ahogy a 5.1 olvasná (BOM-mal
  UTF-8, nélküle cp1252), betűre azonos a szándékolt UTF-8 szöveggel. A szimulált szöveget
  a `T1p/ps51-read` a `pwsh` parserével is értelmezi.
"""

import re
import subprocess

from .config import ROOT

BOM = b"\xef\xbb\xbf"

BASH4 = [
    (re.compile(r"\$\{[A-Za-z_][A-Za-z0-9_]*(?:\[[^]]*\])?(,,?|\^\^?)\}"), "kis- / nagybetűsítő kifejtés (bash 4)"),
    (re.compile(r"\bread\b[^\n;|&]*\s-[a-zA-Z]*i\b"), "`read -i` (bash 4)"),
    (re.compile(r"\b(?:mapfile|readarray)\b"), "`mapfile` / `readarray` (bash 4)"),
    (re.compile(r"\bdeclare\s+-[a-zA-Z]*A"), "`declare -A` (bash 4)"),
    (re.compile(r"&>>|\|&"), "`&>>` / `|&` (bash 4)"),
    (re.compile(r"\$\{[A-Za-z_][A-Za-z0-9_]*@[QEPAa]\}"), "`${var@…}` (bash 4.4)"),
]

PS7 = [
    (re.compile(r"\?\?=?"), "`??` / `??=` (PowerShell 7)"),
    (re.compile(r"\}\?\.|\)\?\.|\w\?\.\w|\?\["), "`?.` / `?[` (PowerShell 7)"),
    (re.compile(r"&&|\|\|"), "`&&` / `||` lánc (PowerShell 7)"),
    (re.compile(r"-Parallel\b", re.I), "`-Parallel` (PowerShell 7)"),
    (re.compile(r"-AsHashtable\b", re.I), "`-AsHashtable` (PowerShell 6+)"),
    (re.compile(r"-AsByteStream\b", re.I), "`-AsByteStream` (PowerShell 6+)"),
    (re.compile(r"\$PSStyle\b", re.I), "`$PSStyle` (PowerShell 7.2)"),
]


def product_ps1():
    out = subprocess.run(["git", "ls-files", "*.ps1"], cwd=ROOT, capture_output=True, text=True).stdout
    return [ROOT / p for p in out.split() if not p.startswith("tests/")]


def _code_only_sh(text):
    """A megjegyzés-sorok nélkül (a sor eleji `#`)."""
    return "\n".join("" if l.lstrip().startswith("#") else l for l in text.splitlines())


def _code_only_ps(text):
    """A megjegyzések és a stringek tartalma nélkül — a stringben álló `&&` nem szintaxis."""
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
    """A fájl szövege úgy, ahogy a Windows PowerShell 5.1 olvassa."""
    if data.startswith(BOM):
        return data[len(BOM):].decode("utf-8")
    return data.decode("cp1252", errors="replace")


def check_ps1(path):
    data = path.read_bytes()
    problems = []
    if not data.startswith(BOM) and not data.isascii():
        problems.append(f"{path.name}: nem ASCII, és nincs UTF-8 BOM — a Windows PowerShell 5.1 "
                        f"ANSI-kódlapon olvassa")
    intended = data.removeprefix(BOM).decode("utf-8")
    if ps51_text(data) != intended:
        bad = next(i for i, (a, b) in enumerate(zip(ps51_text(data), intended)) if a != b)
        problems.append(f"{path.name}: a 5.1 olvasási útján a szöveg elcsúszik "
                        f"(az első eltérés a {intended[:bad].count(chr(10)) + 1}. sorban)")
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
