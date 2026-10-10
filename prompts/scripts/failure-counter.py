#!/usr/bin/env python3
"""Determinisztikus futás-napló és leállási számláló a validálás (külön gépi
fájl: `test-report/<mappa>/failure-counter.json`) és a régi markdown-napló
(`--header`, például az `05` saját fájlja) önjavító hurkaihoz.

**Két tároló, két szabály:**
  · a validálás a ciklus mappáját kapja (`failure-counter.py specs/cycle-NN-<név>`),
    és a `test-report/<--folder>/failure-counter.json` fájlba ír (`--folder`
    alapértéke `validate`; a PR körében `pr-validate`) — a validálási riportban
    nincs gépi napló, a riport az embernek szól. Itt a leállás a JAVÍTÁSI
    KÍSÉRLETEKET számolja (lent);
  · minden más útvonal (egy `.md` napló) a régi markdown-naplót kapja, a régi
    per-item korlátokkal, változatlanul (`--header`, `- **Run N (...) - FAIL**`).
Egy `.json` végű fájlútvonal is JSON-módot jelent.

**Egy VALIDÁLÁSI KÖR = EGY futás-bejegyzés.** Részeredményt (pl. „a gyors
tesztek zöldek, a nehezek még nem futottak") TILOS külön futásként naplózni:
a kör eredményét a kör VÉGÉN naplózd, egyszer, az összes bukott itemmel.

**A validálás leállási szabálya (JSON-mód) — legfeljebb három javítási kísérlet,
egy közös számlálóval** (review-, teszt- és kapu-javítás együtt):
  · minden bukott kör után egy javítás jön, tehát a javítási kísérletek száma
    az aktuális validálás bukott köreinek száma. Az aktuális validálás az utolsó
    zöld TELJES kör (`--result PASS --round-type teljes`) vagy az utolsó
    megállás (`--result STOP`) utáni futásokból áll — egy zöld GYORS kör nem
    nullázza a számlálót (utána még megerősítő kör jön);
  · ha a mostani bukott kör után már a (`--max-fixes`+1)-edik javítás jönne →
    exit 3 (a javítási kísérletek elfogytak — „bukás");
  · ha egy item a mostani körrel együtt `--max-recur`-szor (alap 3) bukott az
    aktuális validálásban, vagyis két javítás után is visszajött → exit 4
    (nem javítható eset — emberi döntés kell);
  · `--result STOP`: a validálás emberre vár (hibaleírás készült) — a
    bejegyzés lezárja az aktuális validálást, a következő futás nulláról számol.
  · `--result DRIFT --drift drift-NN`: a validálás egy jóváhagyott driftet épít be
    (új a szerződés) — a bejegyzés lezárja az aktuális validálást, a javítási
    kísérletek számlálója a drift után NULLÁRÓL indul;
  · `--can-open-drift`: nyithat-e a validálás új driftet — ciklusonként legfeljebb
    `--max-drifts` (alap 3) drift születhet a validálásban (a drift-fájlok
    `Létrehozta` mezője: `07-validate` / `pr-validate`); a negyedik szükségessége
    azt jelenti, hogy a ciklus nem konvergál → exit 3, a felhasználó dönt.
  A kör típusa (`--round-type teljes|gyors`, angolul `full|quick`) JSON-módban
  kötelező a PASS és a FAIL bejegyzéshez.

**A markdown-napló régi korlátai** (bármelyik → exit 3), változatlanul:
  1. per-item egymást követő bukás  (--threshold, alap 3)
  2. per-item ÖSSZES bukás a naplóban (--max-item-total, alap 5)
  3. egymást követő FAIL-futások száma (--max-fail-runs, alap 5)

Kilépő kód:
  0  — naplózva, a hurok folytatható (JSON-módban: jöhet a következő javítás)
  3  — naplózva, a korlát betelt (JSON-módban: elfogyott a három javítási kísérlet)
  4  — naplózva, JSON-módban: egy item két javítás után is visszajött
  1  — hiba (pl. rossz argumentum, írási hiba) — ilyenkor a napló NEM módosult,
       a hívó NE naplózzon kézzel, hanem javítsa a hívást és futtassa újra
"""
import argparse
import json
import re
import sys
from lang_keys import ui  # noqa: E402
from pathlib import Path

COUNTER_FILE = "failure-counter.json"


RUN_HEADER_RE = re.compile(r"^\s*-\s*\*\*Run\s+(\d+)\s*\(([^)]*)\)\s*-\s*(PASS|FAIL)\*\*", re.IGNORECASE)
FAILED_ITEM_RE = re.compile(r"^\s*-\s*\*\*Failed Item:\*\*[ \t]*(.+?)\s*$")


def parse_history(text):
    """A meglévő napló futásait adja vissza időrendben (legrégebbi elöl):
    [{"num": int, "ts": str, "result": "PASS"|"FAIL", "items": [str, ...]}, ...].
    Egy futás több bukott itemet is tartalmazhat (több 'Failed Item:' sor)."""
    runs = []
    current = None
    for line in text.splitlines():
        m = RUN_HEADER_RE.match(line)
        if m:
            current = {"num": int(m.group(1)), "ts": m.group(2).strip(),
                       "result": m.group(3).upper(), "items": []}
            runs.append(current)
            continue
        mi = FAILED_ITEM_RE.match(line)
        if mi and current is not None:
            item = mi.group(1).strip()
            if item and item not in current["items"]:
                current["items"].append(item)
    return runs


def resolve_target(raw, folder):
    """(útvonal, json-mód?) — a ciklus mappája → `test-report/<folder>/failure-counter.json`."""
    path = Path(raw)
    if path.is_dir():
        return path / "test-report" / folder / COUNTER_FILE, True
    if not path.exists() and not path.suffix:
        raise SystemExit(f"HIBA: nincs ilyen ciklusmappa: {path} — a napló NEM módosult.")
    return path, path.suffix.lower() == ".json"


def load_json_runs(path):
    """A JSON-napló futásai a markdown-parser alakjában (num / ts / result / items)."""
    if not path.exists():
        return []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise SystemExit(f"HIBA: a számláló-fájl nem olvasható ({path}: {exc}) — "
                         "kézzel ne javítsd; állítsd vissza a verziókezelőből.")
    runs = []
    for r in data.get("runs", []):
        runs.append({"num": int(r.get("run", 0)), "ts": r.get("timestamp", ""),
                     "result": str(r.get("result", "")).upper(),
                     "type": r.get("round_type"),
                     "items": list(r.get("failed_items", [])),
                     "details": r.get("details", ""),
                     "drift": r.get("drift")})
    return runs


def write_json_runs(path, runs, limits):
    data = {
        "note": ui("fc_note"),
        "limits": limits,
        "runs": [{"run": r["num"], "timestamp": r["ts"], "result": r["result"],
                  "round_type": r.get("type"),
                  "failed_items": r["items"], "details": r.get("details", ""),
                  **({"drift": r["drift"]} if r.get("drift") else {})}
                 for r in runs],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def consecutive_count(prior_runs, item):
    """Hány egymást követő (legfrissebb felé) korábbi futásban szerepelt az
    item bukottként, megszakítás nélkül. A mostani futás nincs benne."""
    count = 0
    for run in reversed(prior_runs):
        if run["result"] == "FAIL" and item in run["items"]:
            count += 1
        else:
            break
    return count


def total_count(prior_runs, item):
    """Hányszor bukott az item ÖSSZESEN a naplóban (a láncot megszakító
    PASS-bejegyzésektől függetlenül). A mostani futás nincs benne."""
    return sum(1 for run in prior_runs if run["result"] == "FAIL" and item in run["items"])


def consecutive_fail_runs(prior_runs):
    """Hány egymást követő FAIL-futás áll a napló végén (item-től függetlenül)."""
    count = 0
    for run in reversed(prior_runs):
        if run["result"] == "FAIL":
            count += 1
        else:
            break
    return count


# ── a validálás szabálya (JSON-mód): javítási kísérletek egy közös számlálón ──
ROUND_TYPES = {"teljes": "full", "teljes kör": "full", "full": "full", "full round": "full",
               "gyors": "quick", "gyors kör": "quick", "quick": "quick", "quick round": "quick"}


def normalize_round_type(value):
    return ROUND_TYPES.get((value or "").strip().lower())


def current_validation(runs):
    """Az aktuális validálás futásai: az utolsó zöld TELJES kör vagy az utolsó
    megállás (STOP) utániak. A típus nélküli régi PASS-bejegyzés teljes körnek számít."""
    start = 0
    for idx, run in enumerate(runs):
        if run["result"] in ("STOP", "DRIFT") or (run["result"] == "PASS"
                                                    and run.get("type") != "quick"):
            start = idx + 1
    return runs[start:]


def fix_attempts(window):
    """Hány javítási kísérlet volt/jön: minden bukott kör után egy javítás."""
    return sum(1 for run in window if run["result"] == "FAIL")


def item_failures(window, item):
    return sum(1 for run in window if run["result"] == "FAIL" and item in run["items"])


def print_json_status(runs, max_fixes, max_recur):
    if not runs:
        print("A napló üres (még nem volt futás).")
        return 0
    last = runs[-1]
    kind = {"full": "teljes kör", "quick": "gyors kör"}.get(last.get("type"), "")
    print(f"Utolsó futás: Run {last['num']} ({last['ts']}) - {last['result']}"
          + (f" — {kind}" if kind else ""))
    window = current_validation(runs)
    if not window:
        print(f"Az aktuális validálás még nem kezdődött el (javítási kísérlet: 0/{max_fixes}).")
        return 0
    used = fix_attempts(window)
    print(f"Javítási kísérletek az aktuális validálásban: {used}/{max_fixes}")
    if last["result"] == "FAIL":
        for item in last["items"]:
            print(f"  - {item}: {item_failures(window, item)}/{max_recur} bukás az aktuális validálásban")
    return 0


def print_status(runs, threshold, max_item_total, max_fail_runs):
    """Read-only állapotjelentés: mit mond a napló MOST, naplózás nélkül.
    A hívó ebből tudja a hurok-eleji korai figyelmeztetést megfogalmazni."""
    if not runs:
        print("A napló üres (még nem volt futás).")
        return 0
    last = runs[-1]
    print(f"Utolsó futás: Run {last['num']} ({last['ts']}) - {last['result']}")
    if last["result"] == "FAIL":
        prior = runs[:-1]
        for item in last["items"]:
            c = consecutive_count(prior, item) + 1
            t = total_count(prior, item) + 1
            print(f"  - {item}: {c}/{threshold} egymást követő, {t}/{max_item_total} összes bukás")
    print(f"Egymást követő FAIL-futások: {consecutive_fail_runs(runs)}/{max_fail_runs}")
    return 0



def _force_utf8_output():
    """Windows-kompatibilitás: a konzol örökölt kódlapja (cp852 / cp1250 / cp1252)
    nem tudja megjeleníteni a kimenet tipográfiai és ékezetes karaktereit (—, →, ő, ű),
    és a `print()` ilyenkor `UnicodeEncodeError`-t dob. Ez azért veszélyes, mert a
    kivétel AZUTÁN keletkezne, hogy a szkript a fájlműveletet már elvégezte: a hívó
    ágens hibás kilépő kódot látna egy sikeres művelet után. Ezért a kimenetet
    UTF-8-ra kapcsoljuk, hibatűrő módban (Python 3.7+; régebbin csendben kimarad)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

VALIDATION_CREATORS = ("07-validate", "pr-validate")


def validation_drifts(cycle):
    """A validálásban született driftek sorszámai (a `Létrehozta` mező szerint)."""
    from doc_parsers import cycle_drifts
    out = []
    for num, entry in sorted(cycle_drifts(cycle).items()):
        opener = entry.get("spec") or entry.get("plan")
        if opener and any(c in opener["created_by"] for c in VALIDATION_CREATORS):
            out.append(f"drift-{num}")
    return out


def json_main(args, path, prior_runs):
    """A validálás számlálója: javítási kísérletek egy közös számlálón."""
    if args.can_open_drift:
        cycle = Path(args.history_file)
        made = validation_drifts(cycle)
        print(f"A validálásban született driftek: {len(made)}/{args.max_drifts}"
              + (f" ({', '.join(made)})" if made else ""))
        if len(made) >= args.max_drifts:
            print(f"DRIFT-KORLÁT — a validálás nem nyithat újabb driftet: {args.max_drifts} drift "
                  "után is újabb tartalmi változás kellene, a ciklus nem konvergál. Megállás, "
                  "a felhasználó dönt.")
            return 3
        return 0
    if args.status:
        return print_json_status(prior_runs, args.max_fixes, args.max_recur)
    if args.result == "DRIFT":
        if not args.drift or not re.fullmatch(r"drift-\d{2}", args.drift):
            print("HIBA: a DRIFT eredményhez a --drift drift-NN kötelező.", file=sys.stderr)
            return 1
        if not args.timestamp:
            print("HIBA: --timestamp kötelező (formátum: 'YYYY-MM-DD HH:MM').", file=sys.stderr)
            return 1
        run_num = (max((r["num"] for r in prior_runs), default=0)) + 1
        new_run = {"num": run_num, "ts": args.timestamp, "result": "DRIFT", "type": None,
                   "items": [], "details": args.details, "drift": args.drift}
        try:
            write_json_runs(path, prior_runs + [new_run],
                            {"max_fixes": args.max_fixes, "max_recur": args.max_recur})
        except OSError as exc:
            print(f"HIBA: a napló nem írható ({exc}).", file=sys.stderr)
            return 1
        print(f"Naplózva: Run {run_num} — DRIFT ({args.drift}) → {path}")
        print("A szerződés változott: a javítási kísérletek számlálója nulláról indul.")
        return 0
    if args.result == "ENV":
        # Környezeti hiba (az előkészítés / előfeltétel bukott, a próba-cél nem érhető el):
        # nyom a naplóban, de NEM javítási kísérlet és nem bukott kör — a számlálók érintetlenek.
        if not args.timestamp:
            print("HIBA: --timestamp kötelező (formátum: 'YYYY-MM-DD HH:MM').", file=sys.stderr)
            return 1
        run_num = (max((r["num"] for r in prior_runs), default=0)) + 1
        new_run = {"num": run_num, "ts": args.timestamp, "result": "ENV", "type": None,
                   "items": [], "details": args.details}
        try:
            write_json_runs(path, prior_runs + [new_run],
                            {"max_fixes": args.max_fixes, "max_recur": args.max_recur})
        except OSError as exc:
            print(f"HIBA: a napló nem írható ({exc}).", file=sys.stderr)
            return 1
        print(f"Naplózva: Run {run_num} — ENV (környezeti hiba, nem számlálódik) → {path}")
        return 0
    if not args.result:
        print("HIBA: --result kötelező (vagy használd a --status módot).", file=sys.stderr)
        return 1
    if not args.timestamp:
        print("HIBA: --timestamp kötelező (formátum: 'YYYY-MM-DD HH:MM').", file=sys.stderr)
        return 1
    rtype = normalize_round_type(args.round_type)
    if args.result in ("PASS", "FAIL") and rtype is None:
        print("HIBA: a --round-type kötelező: teljes (full) vagy gyors (quick).", file=sys.stderr)
        return 1
    if args.result == "FAIL" and not args.failed_item:
        print("HIBA: FAIL eredményhez legalább egy --failed-item kell.", file=sys.stderr)
        return 1
    if args.result in ("PASS", "STOP") and args.failed_item:
        print(f"HIBA: {args.result} eredményhez nem adható --failed-item. Egy validálási kör "
              "eredménye vagy teljesen zöld (PASS), vagy FAIL a bukott itemekkel.", file=sys.stderr)
        return 1

    run_num = (max((r["num"] for r in prior_runs), default=0)) + 1
    items = list(dict.fromkeys(args.failed_item)) if args.result == "FAIL" else []
    new_run = {"num": run_num, "ts": args.timestamp, "result": args.result,
               "type": rtype if args.result != "STOP" else None,
               "items": items, "details": args.details if args.result != "PASS" else ""}
    kind = {"full": "teljes kör", "quick": "gyors kör"}.get(rtype, "")
    # Egy kör = egy bejegyzés: a kör lezárása (`round-log.py close`) maga könyvel, ezért egy
    # utána kiadott, azonos hívás (ugyanaz az időbélyeg, eredmény, típus és tétel-halmaz)
    # nem ír második bejegyzést — csak az állapotot adja vissza, ugyanazzal a kilépő kóddal.
    last = prior_runs[-1] if prior_runs else None
    if (last and last.get("ts") == args.timestamp and last.get("result") == args.result
            and last.get("type") == new_run["type"] and set(last.get("items") or []) == set(items)):
        window = current_validation(prior_runs)
        print(f"Már naplózva: Run {last['num']} — {args.result}" + (f" ({kind})" if kind else "")
              + f" → {path} (ugyanez a kör; nem írok második bejegyzést)")
    else:
        window = current_validation(prior_runs) + [new_run]
        try:
            write_json_runs(path, prior_runs + [new_run],
                            {"max_fixes": args.max_fixes, "max_recur": args.max_recur})
        except OSError as exc:
            print(f"HIBA: a napló nem írható ({exc}).", file=sys.stderr)
            return 1
        print(f"Naplózva: Run {run_num} — {args.result}" + (f" ({kind})" if kind else "") + f" → {path}")
    if args.result == "STOP":
        print("Az aktuális validálás lezárva (emberre vár) — a következő futás nulláról számol.")
        return 0
    if args.result == "PASS":
        if rtype == "full":
            print("Zöld teljes kör — a validálás konvergált, a számláló lezárult.")
        else:
            used = fix_attempts(window)
            print(f"Zöld gyors kör — jön a teljes megerősítő kör (javítási kísérlet eddig: "
                  f"{used}/{args.max_fixes}).")
        return 0

    used = fix_attempts(window)
    recurring = [(i, item_failures(window, i)) for i in items
                 if item_failures(window, i) >= args.max_recur]
    for item in items:
        print(f"  - {item}: {item_failures(window, item)}/{args.max_recur} bukás az aktuális validálásban")
    if used > args.max_fixes:
        print(f"ELFOGYOTT A JAVÍTÁSI KÍSÉRLET — a hurok MEGÁLL: {args.max_fixes} javítás után "
              "sincs zöld teljes kör.")
        return 3
    if recurring:
        print("VISSZATÉRŐ HIBA — a hurok MEGÁLL (nem javítható eset): " + "; ".join(
            f"'{i}' {n}. alkalommal bukik, {n - 1} javítás után is" for i, n in recurring))
        return 4
    print(f"Jöhet a(z) {used}. javítási kísérlet ({used}/{args.max_fixes}).")
    return 0


def main():
    _force_utf8_output()
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("history_file",
                        help="a ciklus mappája (→ test-report/<--folder>/failure-counter.json), "
                             "egy .json számláló-fájl, vagy egy markdown napló (pl. az 05 saját fájlja)")
    parser.add_argument("--folder", default="validate",
                        help="a ciklus mappájának megadásakor: a test-report/ alatti mappa "
                             "(alap: validate; a PR körében pr-validate)")
    parser.add_argument("--result", choices=["PASS", "FAIL", "STOP", "DRIFT", "ENV"],
                        help="a mostani VALIDÁLÁSI KÖR eredménye (kötelező, ha nem --status); "
                             "JSON-módban a STOP a validálás megállása (emberre vár) — "
                             "lezárja az aktuális validálást")
    parser.add_argument("--drift", default=None, metavar="drift-NN",
                        help="a DRIFT eredményhez: a beépített drift sorszáma")
    parser.add_argument("--can-open-drift", action="store_true",
                        help="JSON-mód, read-only: nyithat-e a validálás új driftet (exit 3, ha "
                             "már --max-drifts drift született a validálásban)")
    parser.add_argument("--max-drifts", type=int, default=3,
                        help="a validálásban születő driftek felső korlátja ciklusonként (alap: 3)")
    parser.add_argument("--round-type", default=None,
                        help="JSON-módban kötelező a PASS / FAIL mellé: teljes (full) | gyors (quick)")
    parser.add_argument("--max-fixes", type=int, default=3,
                        help="JSON-mód: a javítási kísérletek felső korlátja egy validálásban (alap: 3)")
    parser.add_argument("--max-recur", type=int, default=3,
                        help="JSON-mód: ennyi bukás után egy item nem javítható (alap: 3 — "
                             "két javítás után is visszajött)")
    parser.add_argument("--failed-item", action="append", default=[], metavar="NÉV",
                        help="egy bukott item pontos neve (FAIL esetén ismételhető; test-runner szó szerinti neveivel, DoD esetén a DoD-NN azonosítóval)")
    parser.add_argument("--details", default="", help="rövid hibaleírás a FAIL bejegyzéshez (a futás szintjén jelenik meg)")
    parser.add_argument("--timestamp", metavar="YYYY-MM-DD HH:MM",
                        help="a futás időbélyege (a hívó adja meg — a szkript nem olvas rendszeridőt a determinizmus végett); kötelező, ha nem --status")
    parser.add_argument("--header", default="Validation History",
                        help="markdown-módban a napló szekció címe (alap: 'Validation History')")
    parser.add_argument("--threshold", type=int, default=3,
                        help="per-item egymást követő bukás küszöb (alap: 3)")
    parser.add_argument("--max-item-total", type=int, default=5,
                        help="per-item ÖSSZES bukás küszöb a naplóban (alap: 5) — a megszakított láncot is megfogja")
    parser.add_argument("--max-fail-runs", type=int, default=5,
                        help="egymást követő FAIL-futások küszöbe (alap: 5) — globális backstop divergáló hurokra")
    parser.add_argument("--status", action="store_true",
                        help="read-only: kiírja a napló jelenlegi állapotát (utolsó futás + számlálók), NEM naplóz")
    args = parser.parse_args()

    path, json_mode = resolve_target(args.history_file, args.folder)
    if json_mode:
        return json_main(args, path, load_json_runs(path))
    else:
        existing = path.read_text(encoding="utf-8") if path.exists() else ""
        prior_runs = None

    if args.status:
        return print_status(parse_history(existing), args.threshold, args.max_item_total,
                            args.max_fail_runs)
    if args.result in ("STOP", "DRIFT") or args.can_open_drift:
        print("HIBA: a STOP / DRIFT eredmény és a drift-korlát csak a validálás "
              "JSON-számlálójában értelmes.", file=sys.stderr)
        return 1

    if not args.result:
        print("HIBA: --result kötelező (vagy használd a --status módot).", file=sys.stderr)
        return 1
    if not args.timestamp:
        print("HIBA: --timestamp kötelező (formátum: 'YYYY-MM-DD HH:MM').", file=sys.stderr)
        return 1
    if args.result == "FAIL" and not args.failed_item:
        print("HIBA: FAIL eredményhez legalább egy --failed-item kell.", file=sys.stderr)
        return 1
    if args.result == "PASS" and args.failed_item:
        print("HIBA: PASS eredményhez nem adható --failed-item. Egy validálási kör "
              "eredménye vagy teljesen zöld (PASS), vagy FAIL a bukott itemekkel.", file=sys.stderr)
        return 1

    if f"# {args.header}" not in existing:
        prefix = existing.rstrip()
        existing = (prefix + "\n\n" if prefix else "") + f"# {args.header}\n"
    prior_runs = parse_history(existing)
    run_num = (max((r["num"] for r in prior_runs), default=0)) + 1

    lines = []
    stop_reasons = []
    warnings = []
    if args.result == "PASS":
        lines.append(f"- **Run {run_num} ({args.timestamp}) - PASS**")
    else:
        lines.append(f"- **Run {run_num} ({args.timestamp}) - FAIL**")
        if args.details:
            lines.append(f"  - **Details:** {args.details}")
        for item in args.failed_item:
            n = consecutive_count(prior_runs, item) + 1
            t = total_count(prior_runs, item) + 1
            lines.append(f"  - **Failed Item:** {item}")
            lines.append(f"  - **Consecutive Failures for this item:** {n}")
            lines.append(f"  - **Total Failures for this item:** {t}")
            if n >= args.threshold:
                stop_reasons.append(f"'{item}' — {n} egymást követő bukás (küszöb: {args.threshold})")
            elif t >= args.max_item_total:
                stop_reasons.append(f"'{item}' — összesen {t} bukás a naplóban (küszöb: {args.max_item_total})")
            elif t > n:
                warnings.append(
                    f"'{item}' korábban is bukott (összesen {t}×), de egy közbeeső PASS-bejegyzés "
                    f"megszakította a láncot (most {n}). Ha ugyanabban a validálási körben naplóztál "
                    f"részeredményt (pl. külön a gyors teszteket), az HIBÁS — körönként egyetlen "
                    f"futás-bejegyzés készülhet, a kör végén.")

    fail_runs = consecutive_fail_runs(prior_runs) + (1 if args.result == "FAIL" else 0)
    if args.result == "FAIL" and fail_runs >= args.max_fail_runs:
        stop_reasons.append(
            f"{fail_runs} egymást követő FAIL-futás (küszöb: {args.max_fail_runs}) — a hurok divergál")

    try:
        updated = existing.rstrip() + "\n" + "\n".join(lines) + "\n"
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(updated)
    except OSError as exc:
        print(f"HIBA: a napló nem írható ({exc}).", file=sys.stderr)
        return 1

    print(f"Naplózva: Run {run_num} — {args.result} → {path}")
    if args.result == "FAIL":
        for item in args.failed_item:
            n = consecutive_count(prior_runs, item) + 1
            t = total_count(prior_runs, item) + 1
            print(f"  - {item}: {n}/{args.threshold} egymást követő, {t}/{args.max_item_total} összes bukás")
        print(f"  - egymást követő FAIL-futások: {fail_runs}/{args.max_fail_runs}")
    for w in warnings:
        print(f"FIGYELEM: {w}")
    if stop_reasons:
        print("KÜSZÖB ELÉRVE — a hurok MEGÁLL: " + "; ".join(stop_reasons))
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
