#!/usr/bin/env python3
"""Felsorolások egymás alatt — az egy sorba írt felsorolás jelzése a ciklus artefaktumaiban.

Miért kell: egy bekezdésbe írt `(1) … (2) … (3) …` vagy `(a) … (b) …` felsorolás
olvashatatlan; a ciklus artefaktumaiban (spec, terv, feladatlista, kérdés-fájlok, riportok)
egy felsorolás mindig egymás alatti lista. A szabályt a promptok mondják ki; ez a script
méri, és a fázis-záró commit (`phase-commit.py`) a commit előtt az új sorokra futtatja.

Mit jelez: azt a sort, amelyben kódblokkon és `` `kód` ``-on kívül ugyanabból a
sorozatból legalább két egymást követő jelölő áll — `(1)` `(2)`, `(a)` `(b)`, `1)` `2)`.
Táblázat-sornál a cellák külön számítanak, és a cellán belül a `<br>` választja el a
tételeket (egy tétel egy sor — ez rendben van). Egy magányos jelölő (`(a)`) vagy két nem
egymást követő (`lásd (a), (j)`) nem találat.

Használat:

  list-format-check.py <fájl>… [--lines <fájl>:<tól>-<ig>]…

  --lines  csak ezeket a sorokat méri (a fájlonként több tartomány is megadható); a
           fájl, amelyhez nincs `--lines`, egészében mérődik

Kimenet: `fájl:sor: <részlet>` találatonként, és a teendő (a sor egymás alatti listává
bontása). Kilépő kódok: 0 = nincs találat · 1 = van találat · 2 = használati hiba (nem
olvasható fájl, hibás tartomány)
"""
import argparse
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from lang_keys import doc, ui  # noqa: E402

FENCE_RE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE_RE = re.compile(r"(`+)(?:(?!\1).)+?\1")
BR_RE = re.compile(r"<br\s*/?>", re.IGNORECASE)
# A három sorozat: `(1)`, `(a)`, `1)` — a jelölő előtt nem állhat betű vagy szám (egy
# függvényhívás, `f(1)`, nem felsorolás), utána szóköz, írásjel vagy a sor vége.
SERIES = (
    ("paren-num", re.compile(r"(?<![\w(])\((\d{1,2})\)(?=[\s,.;:!?—–-]|$)"), int),
    ("paren-letter", re.compile(r"(?<![\w(])\(([a-z])\)(?=[\s,.;:!?—–-]|$)"), ord),
    ("num-paren", re.compile(r"(?<![\w(./-])(\d{1,2})\)(?=\s)"), int),
)


def segments(line):
    """A sor mérendő darabjai: táblázat-sornál a cellák, a cellán belül a `<br>` darabjai."""
    text = INLINE_CODE_RE.sub(" ", line)
    parts = text.strip().strip("|").split("|") if text.lstrip().startswith("|") else [text]
    for part in parts:
        yield from BR_RE.split(part)


def is_run_on(line):
    for seg in segments(line):
        for _name, rx, key in SERIES:
            values = [key(m.group(1)) for m in rx.finditer(seg)]
            if any(b == a + 1 for a, b in zip(values, values[1:])):
                return True
    return False


def check_text(text, ranges=None):
    """A találatok sorszámai (1-től). `ranges`: [(tól, ig)] — csak ezek a sorok számítanak;
    a kódblokk állapotát a fájl elejétől követi."""
    hits, in_fence = [], False
    for no, line in enumerate(text.splitlines(), 1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if ranges is not None and not any(a <= no <= b for a, b in ranges):
            continue
        if is_run_on(line):
            hits.append(no)
    return hits


def parse_ranges(specs):
    out = {}
    for spec in specs:
        m = re.match(r"^(.+):(\d+)-(\d+)$", spec)
        if not m or int(m.group(2)) > int(m.group(3)):
            raise ValueError(spec)
        out.setdefault(m.group(1), []).append((int(m.group(2)), int(m.group(3))))
    return out


def main():
    ap = argparse.ArgumentParser(description=doc(__doc__.splitlines()[0], "lfc_doc"))
    ap.add_argument("files", nargs="+", help=ui("lfc_h_files"))
    ap.add_argument("--lines", action="append", default=[], help=ui("lfc_h_lines"))
    args = ap.parse_args()
    try:
        ranges = parse_ranges(args.lines)
    except ValueError as e:
        print(ui("lfc_bad_range", v1=str(e)), file=sys.stderr)
        return 2
    found = 0
    for name in args.files:
        try:
            text = Path(name).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as e:
            print(ui("lfc_unreadable", file=name, v1=str(e)), file=sys.stderr)
            return 2
        lines = text.splitlines()
        for no in check_text(text, ranges.get(name)):
            found += 1
            snippet = lines[no - 1].strip()
            print(f"{name}:{no}: {snippet[:160]}{'…' if len(snippet) > 160 else ''}")
    if found:
        print(ui("lfc_found", n=found))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
