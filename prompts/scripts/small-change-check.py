#!/usr/bin/env python3
"""Az apró út (`as-small-change`) méret-őre — a munkafa változása a fő branch-hez mérve.

Miért kell: az apró út csak nagyon apró, viselkedést nem érintő változásra való (POC,
gyors beavatkozás, pl. egy config map). Hogy a változás belefér-e, azt nem a modell
becsli, hanem ez a script méri: a változott fájlok száma, a hozzáadott + törölt sorok
összege, és hogy a változás érint-e tesztfájlt (az viselkedés-változásra utal).

Mit mér:
  · `git diff --numstat <fő branch>` — a követett fájlok változása (a munkafa és az
    index együtt), bináris fájlnál 0 sor;
  · `git ls-files --others --exclude-standard` — a nem követett új fájlok, a soraik
    hozzáadottként; a `test-runs/` (a gyors ellenőrzések kimenete) nem számít;
  · a tesztfájlok: a `conventions.md` `### Tesztfájl-helyek` táblájának globjai.

A határ a `conventions.md` `Apró út határa` mezőjéből (`3 fájl / 30 sor`); ha a mező
hiányzik, ez az alapérték. Az ajánlás a túllépésnél: ha a fájlszám VAGY a sorszám a
határ háromszorosa fölött van → teljes ciklus (`/as-add-cycles`); egyébként — a
tesztfájl-érintést is beleértve — quick-flow (`/as-quick-flow input: <a leírás>`).

Használat (a projekt gyökeréből):

  small-change-check.py [--base <ref>] [--conventions conventions.md] [--json]

  --base   a fő branch ref-je; alapból a `conventions.md` `Fő branch` mezője (`main`)

Kilépő kódok: 0 = belefér az apró útba · 1 = nem fér bele (a kimenet a szintet és a
pontos parancsot adja) · 2 = használati hiba (nincs git, a fő branch nem oldható fel)
"""
import argparse
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lang_keys import commands, doc, fld, ui  # noqa: E402
from doc_parsers import _glob_regex  # noqa: E402

DEFAULT_FILES, DEFAULT_LINES = 3, 30
FULL_FACTOR = 3
IGNORED_PREFIXES = ("test-runs/",)


def git(args):
    try:
        return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None


def conv_text(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError:
        return ""


def conv_field(text, key):
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld(key)) + r"(?:\s*\([^)*]*\))?:\*\*[ \t]*(.*)$",
                  text, re.MULTILINE)
    return m.group(1).strip() if m else None


def limits(text):
    """(fájl, sor) a `Apró út határa` mezőből: az első két egész szám; hiányzó vagy
    olvashatatlan mezőnél az alapérték."""
    value = conv_field(text, "f_small_change_limit")
    nums = [int(n) for n in re.findall(r"\d+", re.sub(r"_\(.*?\)_", "", value or ""))]
    if len(nums) >= 2 and nums[0] > 0 and nums[1] > 0:
        return nums[0], nums[1]
    return DEFAULT_FILES, DEFAULT_LINES


def main_ref(explicit, text):
    names = [explicit] if explicit else []
    if not explicit:
        value = conv_field(text, "f_main_branch") or ""
        m = re.match(r"[\w./-]+", value.strip("`").strip())
        names += ([m.group(0)] if m else []) + ["main", "master"]
    for ref in names:
        r = git(["rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"])
        if r is not None and r.returncode == 0:
            return ref
    return None


def test_globs(conventions):
    """A `### Tesztfájl-helyek` tábla globjai (a `test-inventory-check.py` olvasójával)."""
    try:
        spec = importlib.util.spec_from_file_location("_tic", HERE / "test-inventory-check.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        globs = mod.declared_globs(conv_text(conventions))
    except Exception:          # noqa: BLE001 — régi telepítés: tesztfájl-érintés nélkül mér
        return []
    return [g.strip("`") for patterns in globs.values() for g in patterns if g.strip("`")]


def measure(base):
    """{út: sorok} — a követett változás a fő branch-hez és a nem követett új fájlok."""
    changed = {}
    r = git(["diff", "--numstat", base])
    for line in (r.stdout if r is not None and r.returncode == 0 else "").splitlines():
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        added, deleted, path = parts[0], parts[1], parts[2]
        if " => " in path:
            path = re.sub(r"\{[^}]* => ([^}]*)\}", r"\1", path).split(" => ")[-1]
        n = (int(added) if added.isdigit() else 0) + (int(deleted) if deleted.isdigit() else 0)
        changed[path] = changed.get(path, 0) + n
    r = git(["ls-files", "--others", "--exclude-standard"])
    for path in (r.stdout if r is not None and r.returncode == 0 else "").splitlines():
        if not path:
            continue
        try:
            n = len(Path(path).read_text(encoding="utf-8", errors="replace").splitlines())
        except OSError:
            n = 0
        changed[path] = changed.get(path, 0) + n
    return {p: n for p, n in changed.items() if not p.startswith(IGNORED_PREFIXES)}


def main():
    ap = argparse.ArgumentParser(description=doc(__doc__.splitlines()[0], "scc_doc"))
    ap.add_argument("--base", default=None, help=ui("scc_h_base"))
    ap.add_argument("--conventions", default="conventions.md", help=ui("scc_h_conventions"))
    ap.add_argument("--json", action="store_true", help=ui("scc_h_json"))
    args = ap.parse_args()

    r = git(["rev-parse", "--show-toplevel"])
    if r is None or r.returncode != 0:
        print(ui("scc_no_git"), file=sys.stderr)
        return 2
    text = conv_text(args.conventions)
    base = main_ref(args.base, text)
    if not base:
        print(ui("scc_no_base", v1=fld("f_main_branch")), file=sys.stderr)
        return 2
    max_files, max_lines = limits(text)
    changed = measure(base)
    files, lines = len(changed), sum(changed.values())
    patterns = [_glob_regex(g) for g in test_globs(args.conventions)]
    tests = sorted(p for p in changed if any(rx.match(p) for rx in patterns))

    over = files > max_files or lines > max_lines or bool(tests)
    if not over:
        level, command = "ok", None
    elif files > FULL_FACTOR * max_files or lines > FULL_FACTOR * max_lines:
        level, command = "full", "/as-add-cycles"
    else:
        level, command = "quick-flow", ui("scc_cmd_quick_flow")
    command = commands(command)
    data = {"base": base, "files": files, "lines": lines, "limit_files": max_files,
            "limit_lines": max_lines, "test_files": tests, "paths": sorted(changed),
            "level": level, "command": command}
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(ui("scc_measured", files=files, lines=lines, max_files=max_files, max_lines=max_lines,
                 base=base))
        if tests:
            print(ui("scc_test_files", v1=", ".join(tests)))
        if level == "ok":
            print(ui("scc_ok"))
        else:
            print(ui("scc_over_full" if level == "full" else "scc_over_quick", factor=FULL_FACTOR))
            print("```")
            print(command)
            print("```")
    return 0 if level == "ok" else 1


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    sys.exit(main())
