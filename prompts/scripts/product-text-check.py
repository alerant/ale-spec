#!/usr/bin/env python3
"""A termék szövegének visszaesés elleni kapuja (`PT1`).

Miért kell: a keret fejlesztésének belső anyagai (`improve-list*.md`,
`meta-improve-prompts.md`) nem a termék részei. A dokumentáció és a telepített
kimenet olyan olvasónak szól, aki ezeket nem látja — egy `(L16-D25)` zárójel
vagy egy „a list16 utáni állapot" számára feloldhatatlan. A kapu megakadályozza,
hogy a következő kör első új bekezdése visszahozza őket.

Amit a termék szövegében tilt (FAIL):
  PT1  `list<NN>` — hivatkozás egy improve-listára
  PT2  `improve-list`, `meta-improve-prompts` — a belső anyagok neve
  PT3  `L<NN>-D<nn>` — döntés-azonosító
  PT4  `7/<betű>` — hivatkozás a meta-prompt elveire (szóhatárral: a `24/7` nem)
  PT5  `próz…` / `prose` — a „próza" szó (jelentés szerint cserélendő)

A „termék": `README.md`, `README-HU.md`, `ale-spec-directory-structure.md`, a
`docs/` fa, `prompts/{skills,shared,agents}-{hu,en}/`, `prompts/lang/`,
`prompts/scripts/`, `prompts/ci/`, `install.sh`, `install.ps1`.
NEM termék: `prompts/improve-list*.md`, `prompts/meta-improve-prompts.md`.

Kivételek: a `EXEMPT` lista (fájl + minta + indok) — kicsi és indokolt marad.

Használat:
  product-text-check.py                 # teljes kimenet
  product-text-check.py --check         # csak a verdikt + a találatok
  product-text-check.py --root <repó>   # a repó gyökere (alap: a szkript helyéből)

Kilépő kód: 0 = tiszta, 1 = legalább egy találat, 2 = használati hiba.

REPÓ-KARBANTARTÓ eszköz: a célprojektbe NEM települ.
"""
import argparse
import re
import sys
from pathlib import Path

RULES = [
    ("PT1", re.compile(r"\blist\d+\b", re.IGNORECASE)),
    ("PT2", re.compile(r"improve-list|meta-improve-prompts", re.IGNORECASE)),
    ("PT3", re.compile(r"\bL\d+-D\d+")),
    ("PT4", re.compile(r"(?<![\w/])7/[a-z]\b")),
    ("PT5", re.compile(r"pr[óo]z\w*|\bprose\b", re.IGNORECASE)),
]

# (fájl-részlet, minta-részlet, indok) — a találat sorában a minta szerepel
EXEMPT = [
    ("prompts/scripts/product-text-check.py", "", "a kapu maga a mintákat tartalmazza"),
    ("prompts/scripts/improvement-status.py", "",
     "repó-karbantartó (nem települ): a fejlesztési körök fájlneveit olvassa és írja"),
]

ROOT_FILES = ["README.md", "README-HU.md", "ale-spec-directory-structure.md",
              "install.sh", "install.ps1"]
TREES = ["docs", "prompts/skills-hu", "prompts/skills-en", "prompts/shared-hu",
         "prompts/shared-en", "prompts/agents-hu", "prompts/agents-en",
         "prompts/lang", "prompts/scripts", "prompts/ci"]
SKIP_PARTS = {"__pycache__", ".git"}


def product_files(root):
    for name in ROOT_FILES:
        p = root / name
        if p.is_file():
            yield p
    for tree in TREES:
        base = root / tree
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*")):
            if p.is_file() and not (SKIP_PARTS & set(p.parts)) and p.suffix != ".pyc":
                yield p


def exempt(rel, line):
    return any(f in rel and m in line for f, m, _ in EXEMPT)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    root = Path(args.root)
    if not (root / "prompts").is_dir():
        print(f"használati hiba: nincs prompts/ mappa itt: {root}", file=sys.stderr)
        return 2
    hits = 0
    files = 0
    for p in product_files(root):
        files += 1
        rel = p.relative_to(root).as_posix()
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if exempt(rel, line):
                continue
            for code, rx in RULES:
                m = rx.search(line)
                if m:
                    hits += 1
                    print(f"FAIL {code} {rel}:{n}: {m.group(0)!r}")
    verdict = "PASS" if hits == 0 else "FAIL"
    print(f"{verdict}: {files} fájl, {hits} találat")
    return 0 if hits == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
