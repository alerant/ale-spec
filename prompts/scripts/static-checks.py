#!/usr/bin/env python3
"""A statikus és biztonsági ellenőrzések futtatása a `conventions.md` listájából —
determinisztikusan, egy forrásból, a fejlesztő gépén és a PR körében is.

Miért kell: a validálás statikus lépése (a Sonar-elemzés indítása, lint, típus-
ellenőrzés, függőség- és titok-szkenner) ugyanazt kell, hogy futtassa helyben és
a CI-ben. Ha a parancsot a pipeline adja, vagy az ágens a leírásból rakja össze, a
két futás csendben eltér. Ezért a lista a `conventions.md` egy szekciójában él,
soronként a parancs SZÓ SZERINT, és ez a script futtatja — a pipeline csak a
környezetet adja (futtatókép, hálózat, titkok env varban).

A szekció várt alakja (a fejléc szövege nem számít, az OSZLOPSORREND igen):

  ## Statikus és biztonsági ellenőrzések

  | Ellenőrzés | Parancs | Bukás |
  |---|---|---|
  | sonar | `sonar-scanner -Dsonar.projectKey=shop` | `sonar-gate.py` küszöbei |
  | lint | `npm run lint` | kilépő kód ≠ 0 |
  | függőségek | `npm audit --audit-level=high` | kilépő kód ≠ 0 |

  · A `Bukás` cellában a `sonar-gate` szó azt jelenti: a sor egy elemzés
    INDÍTÁSA, a minőségi ítéletet a `sonar-gate.py` adja utána. Ha ennek a
    sornak a parancsa nem nulla kóddal tér vissza, az elemzés el sem indult —
    ez környezeti hiba, nem a kód bukása (exit 4).
  · Minden más sorban a nem nulla kilépő kód a kör bukott eleme
    (`static: <ellenőrzés>`), amit a javító hurok javíthat (exit 1).
  · A parancsban a `{round}` helyőrző a kör mappája (repó-gyökér bázisú
    útvonal) — oda írhat riportot; a `{cycle}` a ciklus (`cycle-NN`), a
    `Sonar mode: central` projekt-kulcsához: `<projekt-kulcs>-{cycle}`.
  · `Sonar mode: none` esetén a `sonar-gate` sor kimarad (és ezt kiírja).
  · Üres tábla (vagy egy `—` sor) = a projekt kimondta, hogy nincs ilyen
    ellenőrzése: exit 0.

Kimenet: soronként az ellenőrzés neve, a parancs, a kilépő kód és az ítélet; a
`--round-dir` mappába `static-checks.json` és ellenőrzésenként egy
`static-<név>.log` kerül (a nyers kimenet NEM kerül a hívó kontextusába).

Kilépő kód: 0 = minden ellenőrzés zöld (az elemzések elindultak)
            1 = legalább egy ellenőrzés bukott (javítható)
            2 = használati hiba, a `conventions.md`-ben nincs ilyen szekció, vagy
                egy sorában sablon-helyőrző áll (a projekt-konvenció hiánya: a
                `00` sablonja szerint pótolandó)
            4 = egy elemzés el sem indult (környezeti hiba — nem javítható a kódban)
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from lang_keys import sec
from secrets_env import load_secrets
from sonar_common import cycle_token, read_mode

SEP_RE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
EMPTY = {"", "-", "–", "—", "n/a", "nincs", "none"}


def parse_checks(conventions_text):
    """[{name, command, sonar}] a szekció táblájából, vagy None, ha nincs szekció."""
    title = sec("cv_static_checks")
    m = re.search(r"^##\s+" + re.escape(title) + r"\s*$", conventions_text,
                  re.MULTILINE | re.IGNORECASE)
    if not m:
        return None
    tail = conventions_text[m.end():]
    nxt = re.search(r"^##\s", tail, re.MULTILINE)
    lines = (tail[:nxt.start()] if nxt else tail).splitlines()
    rows, in_table = [], False
    for line in lines:
        if SEP_RE.match(line):
            in_table = True
            continue
        if not in_table or not line.strip().startswith("|"):
            if in_table and line.strip() and not line.strip().startswith("|"):
                in_table = False
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        while len(cells) < 3:
            cells.append("")
        name, command, failure = cells[0].strip("`* "), cells[1], cells[2]
        command = command.strip()
        if command.startswith("`") and command.endswith("`"):
            command = command[1:-1].strip()
        if name.lower() in EMPTY or command.lower() in EMPTY:
            continue
        rows.append({"name": name, "command": command,
                     "sonar": "sonar-gate" in failure.lower()})
    return rows


def slug(name):
    return re.sub(r"[^\w.-]+", "-", name.strip().lower()).strip("-") or "check"


def _force_utf8_output():
    """Windows-kompatibilitás: UTF-8 kimenet, hibatűrő módban."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main():
    _force_utf8_output()
    load_secrets()  # a scanner gyermekfolyamatként örökli az env varokat
    ap = argparse.ArgumentParser(description="Statikus és biztonsági ellenőrzések a conventions.md listájából.")
    ap.add_argument("--conventions", default="conventions.md")
    ap.add_argument("--round-dir", required=True,
                    help="a kör mappája (repó-gyökér bázisú útvonal) — ide kerülnek a naplók")
    ap.add_argument("--only", action="append", default=[],
                    help="csak ez az ellenőrzés fusson (ismételhető — gyors körben a bukott elem)")
    ap.add_argument("--cycle", default=None,
                    help="a ciklus mappája vagy neve (`{cycle}` helyőrző); alapból a --round-dir-ből")
    ap.add_argument("--timeout", type=int, default=1800, help="ellenőrzésenként, másodpercben")
    args = ap.parse_args()

    conv = Path(args.conventions)
    if not conv.is_file():
        print(f"HIBA: nincs ilyen fájl: {conv}", file=sys.stderr)
        return 2
    checks = parse_checks(conv.read_text(encoding="utf-8"))
    if checks is None:
        print(f"HIBA: a `{conv}`-ben nincs `## {sec('cv_static_checks')}` szekció — a "
              "statikus lépés nem találgat parancsot. Pótold a szekciót a projekt-konvenciók "
              "sablonja szerint (ha nincs ilyen ellenőrzés, egy üres táblával, kimondva).",
              file=sys.stderr)
        return 2
    placeholders = [c["name"] for c in checks if re.fullmatch(r"<[^<>]*>", c["command"])]
    if placeholders:
        print("HIBA: kitöltetlen sor a listában (sablon-helyőrző a parancs helyén): "
              + ", ".join(placeholders) + " — pótold a valós parancsot, vagy töröld a sort.",
              file=sys.stderr)
        return 2
    if args.only:
        wanted = {o.strip().lower() for o in args.only}
        unknown = wanted - {c["name"].lower() for c in checks}
        if unknown:
            print("HIBA: nincs ilyen ellenőrzés a listában: " + ", ".join(sorted(unknown)),
                  file=sys.stderr)
            return 2
        checks = [c for c in checks if c["name"].lower() in wanted]
    if not checks:
        print(f"· a `## {sec('cv_static_checks')}` lista üres — nincs futtatandó ellenőrzés")
        return 0

    round_dir = Path(args.round_dir)
    round_dir.mkdir(parents=True, exist_ok=True)
    cycle = cycle_token(args.cycle, round_dir.as_posix())
    mode, mode_err = read_mode(conv)
    if mode_err and any(c["sonar"] for c in checks):
        print("HIBA: " + mode_err, file=sys.stderr)
        return 2
    if mode == "none":
        skipped = [c["name"] for c in checks if c["sonar"]]
        for name in skipped:
            print(f"- {name}: kihagyva (Sonar mode: none)")
        checks = [c for c in checks if not c["sonar"]]
        if not checks:
            return 0
    if any("{cycle}" in c["command"] for c in checks) and not cycle:
        print("HIBA: a parancsban `{cycle}` áll, de a ciklus nem állapítható meg — add meg a --cycle kapcsolóval.",
              file=sys.stderr)
        return 2
    results, failed, not_started = [], [], []
    for c in checks:
        cmd = c["command"].replace("{round}", round_dir.as_posix()).replace("{cycle}", cycle or "{cycle}")
        log = round_dir / f"static-{slug(c['name'])}.log"
        try:
            proc = subprocess.run(cmd, shell=True, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", timeout=args.timeout)
            code, out = proc.returncode, (proc.stdout or "") + (proc.stderr or "")
        except subprocess.TimeoutExpired:
            code, out = 124, f"időtúllépés ({args.timeout} s)"
        log.write_text(out, encoding="utf-8")
        if code == 0:
            verdict = "elindult — az ítéletet a sonar-gate.py adja" if c["sonar"] else "✓ zöld"
        elif c["sonar"]:
            verdict = f"✗ az elemzés el sem indult (kilépő kód {code}) — környezeti hiba"
            not_started.append(c["name"])
        else:
            verdict = f"✗ bukott (kilépő kód {code})"
            failed.append(c["name"])
        results.append({"name": c["name"], "command": cmd, "exit": code,
                        "analysis": c["sonar"], "log": log.as_posix(), "verdict": verdict})
        print(f"- {c['name']}: `{cmd}` → {verdict} · napló: {log.as_posix()}")

    (round_dir / "static-checks.json").write_text(
        json.dumps({"results": results}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name in failed:
        print(f"failure-counter --failed-item: \"static: {name}\"")
    if not_started:
        print("EREDMÉNY: AZ ELEMZÉS NEM INDULT EL — " + ", ".join(not_started)
              + " (környezeti hiba, a hurok nem javítja)")
        return 4
    if failed:
        print("EREDMÉNY: BUKOTT — " + ", ".join(failed))
        return 1
    print("EREDMÉNY: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
