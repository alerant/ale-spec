#!/usr/bin/env python3
"""A validálási hibaleírások (`failed-validation-NN.md`) sorszáma és lezárása —
determinisztikusan, LLM nélkül.

Miért kell: ha a validálás emberre vár, egy fázistól független hibaleírás
készül a validálás mappájában (`test-report/<mappa>/failed-validation-NN.md`).
A sorszám mappánként folyamatos, és SOSEM hasznosul újra — egy kézzel kiszámolt
sorszám egy törölt vagy átnevezett fájl után csendben ütközne. A leírást annak
az ellenőrzésnek a következő zöld futása zárja le (`Lezárva`), amelyik
létrehozta; a lezárás egy státusz-sor átírása, amit egy elgépelés szintén
csendben elrontana. A tartalmat (mi bukott, miért állt meg a hurok, melyik
fázisban lehet a hiba) a hívó írja a sablon szerint — ez a script csak a
gépies részt végzi.

Alparancsok:
  next  <ciklus> [--folder validate]
        kiírja a következő szabad leírás útvonalát (`path: …`) — a legnagyobb
        meglévő sorszám + 1, a mappában valaha volt fájlok alapján
  list  <ciklus> [--folder validate] [--status bedolgozva]
        a mappa leírásai a státuszukkal; a `--status` szűr (a státusz eleje, kis- és
        nagybetű nélkül, mindkét nyelven — `bedolgozva` = `incorporated`), és ilyenkor a
        sor a ciklushoz képesti útvonal (`test-report/<mappa>/failed-validation-NN.md`) —
        a validálás belépője így ismeri fel, hogy egy hibaleírás bedolgozása után fut
  close <ciklus> [--folder validate] --round <N> --timestamp "YYYY-MM-DD HH:MM" [--ds22]
        a zöld futás után: minden nem lezárt (`Nyitott` / `Bedolgozva …`) leírás
        státuszát `Lezárva`-ra írja, és egy `Lezárta:` sort tesz a fejlécébe (a
        zöld kör és az időpont). Csak a megadott mappa leírásait zárja: a helyi
        validálás a `validate/`-et, a PR köre a `pr-validate/`-et, a zöld
        dev-teszt a `dev-test/`-et (ott nincs kör: a `--round` elmarad). A generált
        dokumentáció kapujából született leírást (a PR köre írja, ha a kapu a
        javítás után bukik) csak a kapu következő zöld futása zárja: alapból
        kimarad, a `--ds22` kapcsolóval pedig CSAK ezek záródnak.

A `<mappa>` = `validate` (alap) | `pr-validate` | `dev-test`.

Kilépő kód: 0 = rendben · 1 = nincs mit tenni hibával (pl. sérült fejléc)
            2 = használati hiba (nem létező ciklusmappa)
"""
import argparse
import re
import sys
from pathlib import Path

from lang_keys import fld, load_keys, st

NAME_RE = re.compile(r"^failed-validation-(\d+)\.md$")


def folder_of(cycle, folder):
    return Path(cycle) / "test-report" / folder


def descriptions(cycle, folder):
    """[(sorszám, útvonal)] a mappa leírásaiból, sorszám szerint."""
    base = folder_of(cycle, folder)
    if not base.is_dir():
        return []
    out = []
    for p in base.iterdir():
        m = NAME_RE.match(p.name)
        if m and p.is_file():
            out.append((int(m.group(1)), p))
    return sorted(out)


def status_line_re():
    return re.compile(r"^\*\*" + re.escape(fld("f_status")) + r":\*\*[ \t]*(.*)$", re.MULTILINE)


def status_of(text):
    m = status_line_re().search(text)
    return m.group(1).strip() if m else None


def cmd_next(args):
    existing = descriptions(args.cycle, args.folder)
    n = (existing[-1][0] if existing else 0) + 1
    path = folder_of(args.cycle, args.folder) / f"failed-validation-{n:02d}.md"
    print(f"path: {path.as_posix()}")
    if existing:
        print(f"előző: {existing[-1][1].name} ({status_of(existing[-1][1].read_text(encoding='utf-8')) or '?'})")
    return 0


_STATUS_ALIASES = {
    "bedolgozva": ("fv_incorporated", "bedolgozva", "incorporated"),
    "incorporated": ("fv_incorporated", "bedolgozva", "incorporated"),
    "nyitott": ("fv_open", "nyitott", "open"),
    "open": ("fv_open", "nyitott", "open"),
    "lezárva": ("fv_closed", "lezárva", "closed"),
    "closed": ("fv_closed", "lezárva", "closed"),
}


def status_words(wanted):
    aliases = _STATUS_ALIASES.get(wanted.strip().lower())
    if not aliases:
        return [wanted.strip().lower()]
    key, *words = aliases
    return list(dict.fromkeys([st(key).lower(), *words]))


def cmd_list(args):
    items = descriptions(args.cycle, args.folder)
    if args.status:
        words = status_words(args.status)
        hits = [(p, status_of(p.read_text(encoding="utf-8")) or "") for _, p in items]
        hits = [(p, s_) for p, s_ in hits if any(s_.lower().startswith(w) for w in words)]
        for p, s_ in hits:
            print(f"{p.relative_to(Path(args.cycle)).as_posix()}: {s_}")
        if not hits:
            print(f"nincs `{args.status}` állapotú hibaleírás a `{args.folder}/` mappában")
        return 0
    if not items:
        print(f"nincs hibaleírás a `{args.folder}/` mappában")
        return 0
    for _, p in items:
        print(f"{p.name}: {status_of(p.read_text(encoding='utf-8')) or '?'}")
    return 0


def is_ds22_born(text):
    """A generált dokumentáció kapujából született leírás: az `Ellenőrzés` mezője
    a `pr-round.py describe --kind ds22` által írt érték."""
    ui = load_keys().get("ui", {})
    label, marker = ui.get("fv_check"), ui.get("fv_check_ds22")
    if not label or not marker:
        return False
    m = re.search(r"^\*\*" + re.escape(label) + r":\*\*[ \t]*(.*)$", text, re.MULTILINE)
    return bool(m) and m.group(1).strip() == marker


def cmd_close(args):
    closed_word = st("fv_closed")
    items = descriptions(args.cycle, args.folder)
    changed, bad = [], []
    for _, p in items:
        text = p.read_text(encoding="utf-8")
        if is_ds22_born(text) != bool(getattr(args, "ds22", False)):
            continue
        status = status_of(text)
        if status is None:
            bad.append(p.name)
            continue
        if status.lower().startswith(closed_word.lower()):
            continue
        text = status_line_re().sub(f"**{fld('f_status')}:** {closed_word}", text, count=1)
        # a dev-tesztnek nincsenek körei: a lezáró a mappa zöld futása
        where = ("`ds22-gate-check.py`" if args.ds22 else
                 f"`test-report/{args.folder}/`" if args.folder == "dev-test" else
                 f"`test-report/{args.folder}/round-{int(args.round):02d}/`")
        stamp = f"**{fld('f_fv_closed_by')}:** {where} — {args.timestamp}"
        lines = text.split("\n")
        idx = next(i for i, l in enumerate(lines) if status_line_re().match(l))
        lines.insert(idx + 1, stamp)
        p.write_text("\n".join(lines), encoding="utf-8")
        changed.append(f"{p.name} ({status} → {closed_word})")
    for c in changed:
        print(f"lezárva: {c}")
    if not changed:
        print(f"nincs lezárandó hibaleírás a `{args.folder}/` mappában")
    if bad:
        print("HIBA: nincs státusz-sor ezekben (kézzel nézd meg): " + ", ".join(bad),
              file=sys.stderr)
        return 1
    return 0


def _force_utf8_output():
    """Windows-kompatibilitás: UTF-8 kimenet, hibatűrő módban (a fájlművelet után
    keletkező `UnicodeEncodeError` hamis kilépő kódot adna)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def _field_value(text, key):
    m = re.search(r"^\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.*)$", text, re.MULTILINE)
    return m.group(1).strip() if m else None


def _section(text, title_words):
    """A `## …` szakasz törzse, amelynek címe a megadott szavak egyikével kezdődik."""
    lines = text.splitlines()
    out, inside = [], False
    for line in lines:
        if line.startswith("## "):
            inside = any(line[3:].strip().lower().startswith(w.lower()) for w in title_words)
            continue
        if inside:
            out.append(line)
    return "\n".join(out)


def cmd_check(args):
    """A hibaleírás kiváltó okának gépi ellenőrzése a commit előtt: a `Kiváltó ok` és az
    `Ellenőrzés módja` mező megvan; `ellenőrzött`-nél a megnevezett fájl a bizonyíték-
    mappában (a leírás mappájához képest) vagy a `fájl:sor` a repóban létezik; `feltevés`-nél a
    „Hogyan folytasd” első lépése az ok ellenőrzése, nem a javító parancs; előzmény mellett
    az előzmény okának mondata megvan. Hiba → exit 1 a hiányzó elem nevével."""
    path = Path(args.file)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        print(f"HIBA: nem olvasható: {path}", file=sys.stderr)
        return 2
    problems = []
    cause = _field_value(text, "f_fv_cause")
    method = _field_value(text, "f_fv_check_method")
    if not cause or cause.startswith("<"):
        problems.append(f"hiányzik a `{fld('f_fv_cause')}` mező (`{st('fv_cause_verified')}` | `{st('fv_cause_assumed')}`)")
    if not method or method.startswith("<"):
        problems.append(f"hiányzik az `{fld('f_fv_check_method')}` mező")
    low = (cause or "").strip("` ").lower()
    verified = low.startswith(st("fv_cause_verified").lower())
    assumed = low.startswith(st("fv_cause_assumed").lower())
    if cause and not cause.startswith("<") and not (verified or assumed):
        problems.append(f"a `{fld('f_fv_cause')}` értéke ismeretlen (`{cause}`) — `{st('fv_cause_verified')}` vagy "
                        f"`{st('fv_cause_assumed')}`")
    if verified and method:
        refs = re.findall(r"`([^`]+)`", method) or [method.split()[0]]
        found = False
        for ref in refs:
            ref = ref.strip()
            m = re.match(r"^(.+?):(\d+)(?:[-–]\d+)?$", ref)
            candidates = [path.parent / ref, Path(args.repo) / ref]
            if m:
                candidates += [Path(args.repo) / m.group(1)]
            if any(c.exists() for c in candidates):
                found = True
                break
        if not found:
            problems.append(f"`{fld('f_fv_cause')}: {st('fv_cause_verified')}`, de az `{fld('f_fv_check_method')}` "
                            f"fájlja nincs meg a bizonyíték-mappában (`{path.parent.as_posix()}`) és a repóban sem: "
                            + ", ".join(f"`{r}`" for r in refs))
    if assumed:
        how = _section(text, ("Hogyan folytasd", "How to continue"))
        first = next((l.strip() for l in how.splitlines() if l.strip()), "")
        word = load_keys().get("ui", {}).get("fv_first_check_hu_en", "Előbb az ok ellenőrzése")
        if not (first.lower().lstrip("*_>„\"").startswith(word.lower())
                or first.lower().lstrip("*_>„\"").startswith("előbb az ok ellenőrzése")
                or first.lower().lstrip("*_>„\"").startswith("first verify the cause")):
            problems.append(f"`{fld('f_fv_cause')}: {st('fv_cause_assumed')}`, de a „Hogyan folytasd” első lépése "
                            f"nem az ok ellenőrzése (a sor így kezdődjön: „{word}: …”), hanem: `{first[:80]}`")
    prior = _field_value(text, "f_fv_predecessor") if "f_fv_predecessor" in load_keys().get("fields", {}) else None
    if prior is None:
        m = re.search(r"^\*\*(?:Előzmény|Predecessor):\*\*[ \t]*(.*)$", text, re.MULTILINE)
        prior = m.group(1).strip() if m else None
    if prior and prior.strip("` ") not in ("—", "-", "") and not prior.startswith("<"):
        pc = _field_value(text, "f_fv_prior_cause")
        ok_words = [st(k).lower() for k in ("fv_prior_same", "fv_prior_other", "fv_prior_unexamined")]
        if not pc or not any(pc.strip("` ").lower().startswith(w) for w in ok_words):
            problems.append(f"van előzmény (`{prior}`), de hiányzik vagy érvénytelen „{fld('f_fv_prior_cause')}” "
                            "mondata (" + " | ".join(f"`{w}`" for w in ok_words) + ")")
    for p_ in problems:
        print(f"✗ {p_}", file=sys.stderr)
    if problems:
        print("VERDICT: FAIL", file=sys.stderr)
        return 1
    print(f"✓ {path.name}: a kiváltó ok rendben ({cause})")
    return 0


def main():
    _force_utf8_output()
    ap = argparse.ArgumentParser(description="A validálási hibaleírások sorszáma és lezárása.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, func in (("next", cmd_next), ("list", cmd_list), ("close", cmd_close)):
        sp = sub.add_parser(name)
        sp.add_argument("cycle", help="a ciklus mappája (specs/cycle-NN-<name>)")
        sp.add_argument("--folder", default="validate",
                        help="a validálás mappája a test-report/ alatt (alap: validate)")
        if name == "list":
            sp.add_argument("--status", default=None,
                            help="csak az ilyen státuszú leírások (pl. bedolgozva / incorporated)")
        if name == "close":
            sp.add_argument("--round", default="0",
                            help="a zöld kör száma (a --ds22 mellett nem kell)")
            sp.add_argument("--timestamp", required=True, help="YYYY-MM-DD HH:MM")
            sp.add_argument("--ds22", action="store_true",
                            help="csak a generált dokumentáció kapujából született leírások "
                                 "(a kapu zöld futása után)")
        sp.set_defaults(func=func)
    sp = sub.add_parser("check", help="a hibaleírás kiváltó okának ellenőrzése a commit előtt")
    sp.add_argument("file", help="a hibaleírás (test-report/<mappa>/failed-validation-NN.md)")
    sp.add_argument("--repo", default=".", help="a repó gyökere a `fájl:sor` feloldásához")
    sp.set_defaults(func=cmd_check, cycle=None)
    args = ap.parse_args()
    if args.cmd == "check":
        return cmd_check(args)
    if not Path(args.cycle).is_dir():
        print(f"HIBA: nincs ilyen ciklusmappa: {args.cycle}", file=sys.stderr)
        return 2
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
