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

  close … --folder dev-test --user-skip "<ok>"
        a dev-teszt kihagyása környezeti hiba után (a `09`): a lezáró sor „a dev-teszt a
        Felhasználó döntésére kimaradt — <ok> — <időpont>”; a lezárt leírást kihagyja (az
        újrafuttatás biztonságos, `exit 0`)
  env-open <ciklus> [--folder dev-test]
        felkínálható-e a dev-teszt kihagyása: a mappa LEGMAGASABB sorszámú leírása nem
        `Lezárva`, és a `Javasolt fázis` mezője környezeti hibát mond (a `doc_parsers.fv_phase_kind`
        szerint — a `phase-close.py` döntési sorrendjével: a `06`, a `08`, a quick-flow, a drift
        és a drift-korlát előbb). `exit 0`: a leírás útvonala (`path: …`) és a `Kiváltó ok` sora;
        `exit 1`: nem kínálható, az okkal

A `<mappa>` = `validate` (alap) | `pr-validate` | `dev-test`.

Kilépő kód: 0 = rendben · 1 = nincs mit tenni hibával (pl. sérült fejléc)
            2 = használati hiba (nem létező ciklusmappa)
"""
import argparse
import re
import sys
from pathlib import Path

from lang_keys import fld, load_keys, st, ui
from doc_parsers import fv_phase_kind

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
        print(ui("fvd_previous", name=existing[-1][1].name, v1=status_of(existing[-1][1].read_text(encoding='utf-8')) or '?'))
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
            print(ui("fvd_no_status", status=args.status, folder=args.folder))
        return 0
    if not items:
        print(ui("fvd_no_description", folder=args.folder))
        return 0
    for _, p in items:
        print(f"{p.name}: {status_of(p.read_text(encoding='utf-8')) or '?'}")
    return 0


def is_ds22_born(text):
    """A generált dokumentáció kapujából született leírás: az `Ellenőrzés` mezője
    a `pr-round.py describe --kind ds22` által írt érték."""
    table = load_keys().get("ui", {})
    label, marker = table.get("fv_check"), table.get("fv_check_ds22")
    if not label or not marker:
        return False
    m = re.search(r"^\*\*" + re.escape(label) + r":\*\*[ \t]*(.*)$", text, re.MULTILINE)
    return bool(m) and m.group(1).strip() == marker


def env_open(cycle, folder="dev-test"):
    """A dev-teszt kihagyásának feltétele: (a leírás útja, a `Kiváltó ok` sora, None), ha a mappa
    legmagasabb sorszámú leírása nyitott, és a `Javasolt fázis` mezője környezeti hiba; különben
    (None, None, az ok szövege)."""
    items = descriptions(cycle, folder)
    if not items:
        return None, None, ui("fvd_env_open_none", folder=folder)
    path = items[-1][1]
    text = path.read_text(encoding="utf-8")
    status = status_of(text) or ""
    if status.lower().startswith(st("fv_closed").lower()):
        return None, None, ui("fvd_env_open_closed", name=path.name)
    phase = _field_value(text, "f_fv_phase") or ""
    if fv_phase_kind(phase) != "env":
        return None, None, ui("fvd_env_open_not_env", name=path.name, phase=phase or "—")
    return path, _field_value(text, "f_fv_cause") or "—", None


def cmd_env_open(args):
    path, cause, why = env_open(args.cycle, args.folder)
    if path is None:
        print(why)
        return 1
    print(ui("fvd_env_open_yes", name=path.name))
    print(f"path: {path.as_posix()}")
    print(f"{fld('f_fv_cause')}: {cause}")
    return 0


def cmd_close(args):
    if getattr(args, "user_skip", None) is not None and not args.user_skip.strip():
        print(ui("fvd_user_skip_empty"), file=sys.stderr)
        return 2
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
        # a dev-tesztnek nincsenek körei: a lezáró a mappa zöld futása — vagy a Felhasználó kihagyása
        where = ("`ds22-gate-check.py`" if args.ds22 else
                 f"`test-report/{args.folder}/`" if args.folder == "dev-test" else
                 f"`test-report/{args.folder}/round-{int(args.round):02d}/`")
        user_skip = (getattr(args, "user_skip", None) or "").strip()
        if user_skip:
            where = f"{ui('fvd_user_skip_closer')} — {user_skip}"
        stamp = f"**{fld('f_fv_closed_by')}:** {where} — {args.timestamp}"
        lines = text.split("\n")
        idx = next(i for i, l in enumerate(lines) if status_line_re().match(l))
        lines.insert(idx + 1, stamp)
        p.write_text("\n".join(lines), encoding="utf-8")
        changed.append(f"{p.name} ({status} → {closed_word})")
    for c in changed:
        print(ui("fvd_closed", c=c))
    if not changed:
        print(ui("fvd_nothing_to_close", folder=args.folder))
    if bad:
        print(ui("fvd_no_status_line") + ", ".join(bad),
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
        print(ui("fvd_unreadable", path=path), file=sys.stderr)
        return 2
    problems = []
    cause = _field_value(text, "f_fv_cause")
    method = _field_value(text, "f_fv_check_method")
    if not cause or cause.startswith("<"):
        problems.append(ui("fvd_c074", v1=fld('f_fv_cause'), v2=st('fv_cause_verified'), v3=st('fv_cause_assumed')))
    if not method or method.startswith("<"):
        problems.append(ui("fvd_c075", v1=fld('f_fv_check_method')))
    low = (cause or "").strip("` ").lower()
    verified = low.startswith(st("fv_cause_verified").lower())
    assumed = low.startswith(st("fv_cause_assumed").lower())
    if cause and not cause.startswith("<") and not (verified or assumed):
        problems.append(ui("fvd_c076", v1=fld('f_fv_cause'), cause=cause, v2=st('fv_cause_verified'), v3=st('fv_cause_assumed')))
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
            problems.append(ui("fvd_c077", v1=fld('f_fv_cause'), v2=st('fv_cause_verified'), v3=fld('f_fv_check_method'), v4=path.parent.as_posix(), v5=", ".join(f"`{r}`" for r in refs)))
    if assumed:
        how = _section(text, ("Hogyan folytasd", "How to continue"))
        first = next((l.strip() for l in how.splitlines() if l.strip()), "")
        word = load_keys().get("ui", {}).get("fv_first_check_hu_en", "Előbb az ok ellenőrzése")
        if not (first.lower().lstrip("*_>„\"").startswith(word.lower())
                or first.lower().lstrip("*_>„\"").startswith("előbb az ok ellenőrzése")
                or first.lower().lstrip("*_>„\"").startswith("first verify the cause")):
            problems.append(ui("fvd_c078", v1=fld('f_fv_cause'), v2=st('fv_cause_assumed'), word=word, v3=first[:80]))
    prior = _field_value(text, "f_fv_predecessor") if "f_fv_predecessor" in load_keys().get("fields", {}) else None
    if prior is None:
        m = re.search(r"^\*\*(?:Előzmény|Predecessor):\*\*[ \t]*(.*)$", text, re.MULTILINE)
        prior = m.group(1).strip() if m else None
    if prior and prior.strip("` ") not in ("—", "-", "") and not prior.startswith("<"):
        pc = _field_value(text, "f_fv_prior_cause")
        ok_words = [st(k).lower() for k in ("fv_prior_same", "fv_prior_other", "fv_prior_unexamined")]
        if not pc or not any(pc.strip("` ").lower().startswith(w) for w in ok_words):
            problems.append(ui("fvd_c079", prior=prior, v1=fld('f_fv_prior_cause'), v2=" | ".join(f"`{w}`" for w in ok_words)))
    for p_ in problems:
        print(f"✗ {p_}", file=sys.stderr)
    if problems:
        print("VERDICT: FAIL", file=sys.stderr)
        return 1
    print(ui("fvd_cause_ok", name=path.name, cause=cause))
    return 0


def main():
    _force_utf8_output()
    ap = argparse.ArgumentParser(description=ui("fvd_h050"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, func in (("next", cmd_next), ("list", cmd_list), ("close", cmd_close), ("env-open", cmd_env_open)):
        sp = sub.add_parser(name)
        sp.add_argument("cycle", help=ui("fvd_h054"))
        sp.add_argument("--folder", default="dev-test" if name == "env-open" else "validate",
                        help=ui("fvd_h055"))
        if name == "list":
            sp.add_argument("--status", default=None,
                            help=ui("fvd_h056"))
        if name == "close":
            sp.add_argument("--round", default="0",
                            help=ui("fvd_h057"))
            sp.add_argument("--timestamp", required=True, help="YYYY-MM-DD HH:MM")
            sp.add_argument("--ds22", action="store_true",
                            help=ui("fvd_h058"))
            sp.add_argument("--user-skip", default=None, metavar=ui("rt_h_reason"),
                            help=ui("fvd_h_user_skip"))
        sp.set_defaults(func=func)
    sp = sub.add_parser("check", help=ui("fvd_h051"))
    sp.add_argument("file", help=ui("fvd_h052"))
    sp.add_argument("--repo", default=".", help=ui("fvd_h053"))
    sp.set_defaults(func=cmd_check, cycle=None)
    args = ap.parse_args()
    if args.cmd == "check":
        return cmd_check(args)
    if not Path(args.cycle).is_dir():
        print(ui("fvd_no_cycle_dir", cycle=args.cycle), file=sys.stderr)
        return 2
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
