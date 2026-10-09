#!/usr/bin/env python3
"""A ciklus drift-állapotának gépi ellenőrzése — determinisztikusan, LLM nélkül.

Miért kell: a jóváhagyott spec és terv tartalmi változása sorszámozott,
jóváhagyott drift (`spec-drift-NN.md`, `plan-drift-NN.md`, a `tasks.md`
`## drift-NN` szekciója). Amíg egy drift jóváhagyásra vár, vagy jóvá van hagyva,
de még nincs beépítve, a ciklus nem mehet tovább (a `06`, a `07`, a `08` és a
ciklusvég nem indul); és a `bedolgozva` drift csak akkor van kész, ha a változás
a dokumentum helyére épült, `(drift-NN)` jelöléssel és napló-sorral. Ezt egy
elgépelés vagy egy megszakadt beépítés csendben elrontaná — ezért gép nézi.

Mit néz (driftenként, a sorszám a ciklusban közös):
  · az állapotot: `jóváhagyásra vár` / `jóváhagyva` → függő drift;
  · a láncot: a nyitó fájlban (a spec-drift, vagy ha az nincs, a plan-drift) ott
    van-e az `Érintett dokumentumok` sor, és minden érintett része megvan-e
    (`spec` → `spec-drift-NN.md`, `plan` → `plan-drift-NN.md`, `tasks` → a
    `tasks.md` `## drift-NN` szekciója); a `nem érintett` részhez az indoklás elég;
  · a beépítést (`bedolgozva`): a dokumentum (`spec.md` / `plan.md`) végén a
    `## Módosítások` napló kap-e sort a drifthez, és a nem táblasor-tételek
    megjelennek-e a helyükön `(drift-NN)` jelöléssel. A táblasorba nem kerül
    jelölés (a cella-ellenőrzés bukná) — azt a napló és a drift-fájl köti.

Használat:
  drift-check.py <ciklus-mappa> [--stage start|after-apply]
  drift-check.py <ciklus-mappa> --next        → a következő szabad sorszám
  drift-check.py <ciklus-mappa> --next-ids [--json]
                                              → a következő szabad `TS-NN` és `TC-NN`

A `--next-ids` azért kell, mert a spec és a terv külön számoz: a `TS-NN` a
spec-ben, a `TC-NN` a tervben születik, de a terv is hivatkozhat (vagy drifttel
felvehet) `TS-NN`-t. Egy új tesztforgatókönyvet hozó drift számát ezért a
`spec.md`, a `plan.md` és a drift-fájlok közös maximumából kell venni, különben
ütközik.

Kilépő kód:
  0 = nincs függő drift, és minden `bedolgozva` drift teljes
  1 = van `jóváhagyásra vár` vagy `jóváhagyva` drift → a hívó fázis nem indul
      (`--stage start`), illetve a driftet nyitó fázis a beépítést folytatja
      (`--stage after-apply`) — a kimenet sorolja
  3 = van `bedolgozva` drift, amelynek beépítése hiányos → javítandó, a kimenet
      tételesen megnevezi
  2 = használati hiba (nem létező mappa, olvashatatlan drift-fejléc)
"""
import argparse
import json
import re
import sys
from pathlib import Path

from doc_parsers import cycle_drifts, section_body
from lang_keys import fld, sec, st


def _force_utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def next_number(drifts):
    """A legnagyobb meglévő sorszám + 1 — az `elvetve` sorszám is foglalt."""
    nums = [int(n) for n in drifts]
    return (max(nums) + 1) if nums else 1


_NEXT_ID_RE = {"TS": re.compile(r"\bTS-(\d+)\b"), "TC": re.compile(r"\bTC-(\d+)\b")}


def next_ids(cycle):
    """{"TS": "TS-NN", "TC": "TC-NN"} — a `spec.md`, a `plan.md` és a
    `spec-drift-NN.md` / `plan-drift-NN.md` fájlok legnagyobb sorszáma + 1."""
    files = [cycle / "spec.md", cycle / "plan.md"]
    files += sorted(cycle.glob("spec-drift-*.md")) + sorted(cycle.glob("plan-drift-*.md"))
    top = {k: 0 for k in _NEXT_ID_RE}
    for path in files:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        for k, rx in _NEXT_ID_RE.items():
            for m in rx.finditer(text):
                top[k] = max(top[k], int(m.group(1)))
    return {k: f"{k}-{n + 1:02d}" for k, n in top.items()}


def _log_rows(doc_text, num):
    """A `## Módosítások` napló sorai, amelyek a drift-NN-re szólnak."""
    body = section_body(doc_text, sec("changes_log"))
    return [l for l in body.splitlines()
            if l.strip().startswith("|") and re.search(rf"\bdrift-{num}\b", l)]


def _is_table_item(item):
    """A futtatási tábla (vagy más tábla) sora: a helyén nincs jelölés."""
    return any(i.startswith("run-table:") for i in item["ids"]) or \
        re.search(r"tábla|table", item["hely"], re.IGNORECASE) is not None


def check_applied(cycle, num, part, drift):
    """A `bedolgozva` rész beépítésének hiányai (szöveges lista)."""
    doc = cycle / f"{part}.md"
    if not doc.is_file():
        return [f"drift-{num}: a `{part}.md` nem létezik — a beépítés nem ellenőrizhető"]
    text = doc.read_text(encoding="utf-8")
    gaps = []
    if not _log_rows(text, num):
        gaps.append(f"drift-{num}: a `{part}.md` végén a `## {sec('changes_log')}` naplóban "
                    f"nincs sor a drifthez (`{part}-drift-{num}.md`)")
    lines = text.splitlines()
    marked = [l for l in lines if f"(drift-{num})" in l]
    for idx, item in enumerate(drift["items"], start=1):
        if _is_table_item(item):
            continue
        anchors = [i for i in item["ids"] if not i.startswith("run-table:")]
        hit = any(any(a in l for a in anchors) for l in marked) if anchors else bool(marked)
        if not hit:
            # a tétel sorszáma a drift-fájl táblájának `#` oszlopa (ha szám), különben a sorrend
            first = item["cells"][0].strip() if item["cells"] else ""
            no = first if first.isdigit() else str(idx)
            what = ", ".join(anchors) if anchors else (item["hely"] or "azonosító nélkül")
            # a várt hely: az első sor, ahol a tétel azonosítója már áll (jelölés nélkül)
            near = next((n for n, l in enumerate(lines, start=1)
                         if f"drift-{num}" not in l and any(re.search(rf"{re.escape(a)}(?!\d)", l) for a in anchors)),
                        None) if anchors else None
            hely_txt = item["hely"] or "—"
            where = (f"a `{part}.md` {near}. sora körül (ott áll most az azonosító, de "
                     f"jelölés nélkül)") if near else \
                (f"a `{part}.md`-ben, a drift-fájl `hely` oszlopa szerint ({hely_txt}); "
                 f"az azonosító a dokumentumban még sehol nem áll")
            hely = f", hely: {item['hely']}" if item["hely"] and anchors else ""
            gaps.append(f"drift-{num}: a `{part}-drift-{num}.md` {no}. tétele ({what}{hely}) nem "
                        f"jelenik meg a `{part}.md`-ben `(drift-{num})` jelöléssel — várt hely: "
                        f"{where}; a beépített sorba kell a `(drift-{num})` jelölés. A tételek "
                        f"számozása a `{part}-drift-{num}.md` `## {sec('drift_items')}` "
                        f"táblájának `#` oszlopát követi")
    return gaps


def evaluate(cycle):
    """(függő lista, hiányos lista, hibák) a ciklus driftjeire."""
    drifts = cycle_drifts(cycle)
    pending, incomplete, errors = [], [], []
    for num in sorted(drifts):
        entry = drifts[num]
        errors += entry["errors"]
        parts = [p for p in ("spec", "plan") if entry[p]]
        if not parts and entry["tasks"]:
            incomplete.append(f"drift-{num}: a `tasks.md`-ben van `## drift-{num}` szekció, de "
                              f"nincs hozzá `spec-drift-{num}.md` / `plan-drift-{num}.md`")
            continue
        if not parts:
            continue
        opener = entry["spec"] or entry["plan"]
        states = {p: entry[p]["state"] for p in parts}
        if any(s is None for s in states.values()):
            for p, s in states.items():
                if s is None:
                    errors.append(f"{p}-drift-{num}.md: ismeretlen `{fld('f_drift_state')}` érték "
                                  f"(`{entry[p]['state_raw']}`)")
            continue
        if opener["state"] == "drift_rejected":
            continue
        open_parts = [p for p, s in states.items() if s in ("drift_pending", "drift_approved")]
        if open_parts:
            for p in open_parts:
                pending.append(f"drift-{num}: `{p}-drift-{num}.md` — {st(states[p])}")
            continue
        # Minden meglévő rész `bedolgozva` (vagy elvetve): a lánc és a beépítés.
        if opener["affected"] is None:
            incomplete.append(f"drift-{num}: a láncot nyitó `{('spec' if entry['spec'] else 'plan')}"
                              f"-drift-{num}.md` fejlécéből hiányzik az "
                              f"`{fld('f_drift_affected')}` sor")
        else:
            for part, touched in opener["affected"].items():
                if not touched:
                    continue
                if part == "tasks":
                    if not entry["tasks"]:
                        pending.append(f"drift-{num}: a `tasks.md` `## drift-{num}` szekciója még "
                                       "nem készült el (a lánc érintett része)")
                elif not entry[part]:
                    pending.append(f"drift-{num}: a `{part}-drift-{num}.md` még nem készült el "
                                   "(a lánc érintett része)")
        for p in parts:
            if states[p] == "drift_applied":
                incomplete += check_applied(cycle, num, p, entry[p])
    return pending, incomplete, errors


def main():
    _force_utf8_output()
    parser = argparse.ArgumentParser(description="A ciklus drift-állapotának ellenőrzése.")
    parser.add_argument("cycle_dir")
    parser.add_argument("--next", action="store_true", help="a következő szabad drift-sorszám")
    parser.add_argument("--next-ids", action="store_true",
                        help="a következő szabad TS-NN és TC-NN (a spec.md, a plan.md és a "
                             "drift-fájlok közös maximuma + 1)")
    parser.add_argument("--json", action="store_true", help="a --next-ids kimenete JSON-ban")
    parser.add_argument("--stage", choices=["start", "after-apply"], default="start",
                        help="start: a fázis indulásakor (függő drift → a fázis nem indul); "
                             "after-apply: egy beépítés után (függő drift → a beépítés folytatódik)")
    args = parser.parse_args()
    cycle = Path(args.cycle_dir)
    if not cycle.is_dir():
        print(f"HIBA: nincs ilyen ciklusmappa: {cycle}", file=sys.stderr)
        return 2
    if args.next:
        print(f"drift-{next_number(cycle_drifts(cycle)):02d}")
        return 0
    if args.next_ids:
        ids = next_ids(cycle)
        if args.json:
            print(json.dumps(ids, ensure_ascii=False))
        else:
            for k, v in ids.items():
                print(f"{k}: {v}")
        return 0
    pending, incomplete, errors = evaluate(cycle)
    print(f"DRIFT-CHECK — {cycle}")
    for e in errors:
        print(f"  ✗ {e}")
    if errors:
        print("VERDICT: HIBA — a drift-fájl fejléce olvashatatlan (a formátum kötött)")
        return 2
    for p in pending:
        print(f"  ⏸ {p}")
    for i in incomplete:
        print(f"  ✗ {i}")
    if pending:
        if args.stage == "start":
            print("VERDICT: FÜGGŐ DRIFT — a fázis nem indul, amíg a drift jóváhagyásra vár vagy "
                  "a beépítése nem fejeződött be. A driftet nyitó fázis viszi végig.")
        else:
            print("VERDICT: FÜGGŐ DRIFT — a beépítés folytatódik (spec → plan → tasks), "
                  "a felhasználó minden részt sorban hagy jóvá.")
        return 1
    if incomplete:
        print("VERDICT: HIÁNYOS BEÉPÍTÉS — a felsorolt tételeket pótold a dokumentumban "
              "(`(drift-NN)` jelölés a helyén, napló-sor a végén).")
        return 3
    print("  ✓ nincs függő drift, a bedolgozott driftek teljesek")
    print("VERDICT: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
