#!/usr/bin/env python3
"""Egy `[CHECK]` futás lefuttatása ÉS naplózása a `check-log.md`-be — egy lépésben.

Miért kell: a `[CHECK]` task parancsát az implementáló ügynök futtatja, a napló
sorát pedig eddig kézzel írta meg. Ebből hibák lettek: rossz darabszám (a
kimenet emlékezetből összefoglalva), egy korábbi futás eredményfájljának
számai (a Gradle a cache-ből „futott", az XML a tegnapi), felülírt
kimenet-fájlok. Ez a segéd a parancsot SZÓ SZERINT futtatja, a kimenetét
taskonként külön fájlba menti, a darabszámokat a futás UTÁN AZONNAL olvassa ki,
és EGY sort fűz a napló táblájához, a `06` sablonjának pontos alakjában — a
`validate-gate-check.py` CK1/RED1 parsere ezt olvassa.

Használat (a projekt gyökeréből — a parancs ott fut):

    python3 <scripts>/check-log-append.py \\
        --log specs/cycle-NN-<name>/test-report/implement/check-log.md \\
        --task T012 [--result-file 'build/test-results/test/TEST-*.xml'] \\
        [--mode normal|validate-loop] [--attempt 2] [--timeout 1800] \\
        -- <a [CHECK] parancs szó szerint>

  A parancs egy argumentumként (idézve) vagy több argumentumként is jöhet; az utóbbit a
  segéd idézve fűzi össze (`shlex.join`, Windows-on `list2cmdline`), így egy szóközös
  argumentum — `python3 -c "import x; …"` — egyben marad.

  --log          a napló; ha nincs, a sablon fejlécével jön létre (mappástul)
  --task         PONTOSAN egy task-azonosító: `T012`, `T030a`, `TREG1`,
                 `TFV02` (task nélküli javítás) — `T` + nagybetűk + számjegyek
                 (+ egy kisbetű)
  --result-file  glob a futtató JUnit XML-jeire; a kör mappáján KÍVÜL is lehet
                 (`build/test-results/test/TEST-*.xml`, `**` is megy). Csak a
                 futás kezdete UTÁN írt fájlok számítanak.
  --mode         `normal` (alap) vagy `validate-loop` (a 07 javító hurka)
  --attempt      a próba sorszáma (`n/3`); alapértelmezésben a naplóban az
                 azonos taskhoz már álló sorok száma + 1
  --timeout      másodperc; lejárta = 124-es kilépési kód

A darabszám forrása, ebben a sorrendben:
  1. `--result-file` → a futás kezdete óta írt JUnit XML-ek összege. Ha egy
     illeszkedő fájl sincs, vagy mind régebbi a futás kezdeténél (jellemzően
     cache-ből „lefutott" Gradle), az OK a sorba kerül, és a kimenet
     összegzőjét próbáljuk meg.
  2. a parancs kimenetének összegzője: pytest (`N passed, M failed, K
     skipped`), jest (`Tests: …`), Maven/Surefire (`Tests run: …, Failures:
     …`), Gradle (`N tests completed, M failed`), unittest — és végül a
     `run-tests.py` általános szövegolvasója.
  3. ha egyik sem ad számot, a sor megnevezi, miért: nincs illeszkedő fájl ·
     régebbi a futás kezdeténél · nincs felismert összegző.
A kimenetben egy teszt-taskhoz tartozó `UP-TO-DATE` / `FROM-CACHE` jelzés
figyelmeztetést tesz a sorba: a teszt ilyenkor NEM futott le.

A sor (6 oszlop, a sablon szerint):

    | <idő> | <task> | <n>/3 | <mód> | `<parancs>` | <✓|✗> <P> passed / <F> failed / <S> skipped — exit <k> — <bukottak> — <napló>: `<log>` — ⚠ <figyelmeztetés> |

A parancsban álló `|` `\\|`-ként kerül a cellába, a sortörés szóközként; a
teljes, változatlan parancs a taskonkénti naplófájl elején áll.

Kilépési kód — SZÁNDÉKOSAN nem a parancsé:
  0 = a sor bekerült a naplóba (a parancs lehetett zöld vagy piros — ezt a
      kimenet utolsó sora mondja: `VERDICT: PASS|FAIL (exit <k>)`); így a
      bukott próba is mindig naplózódik (a `[RED]` task bukása kötelező
      bizonyíték, RED1)
  1 = a napló vagy a kimenet-fájl nem írható
  2 = használati hiba (hiányzó parancs, rossz task-azonosító)
"""

import argparse
import glob
import importlib.util
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from lang_keys import doc, ui  # noqa: E402

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

TASK_ID_FULL = re.compile(r"T[A-Z]*\d+[a-z]?")
# A `validate-gate-check.py` TASK_ID_RE-je — a napló cellájában ezzel kell egyezni.
TASK_ID_RE = re.compile(r"\bT[A-Z]*\d+[a-z]?\b")
# A fájlrendszerek mtime-felbontása (FAT/SMB: 2 s) miatti tűrés.
MTIME_SLACK = 2.0

_MSG = {
    "hu": {
        "title": "# `[CHECK]` futásnapló",
        "intro": "_(Append-only. A 06-implement írja, taskonként. A 07/09 nem ír bele.)_",
        "header": "| Idő | Task | Próba | Mód | Parancs | Eredmény |",
        "mode_normal": "normál",
        "mode_loop": "validate-loop",
        "log": "napló",
        "no_counts": "darabszám nem olvasható",
        "no_file": "nincs a `{glob}` mintára illeszkedő fájl",
        "stale": ("a `{glob}` fájljai régebbiek a futás kezdeténél — valószínűleg "
                  "cache-ből „lefutott”, a teszt nem futott"),
        "unparsable": "a `{glob}` fájljai nem olvashatók JUnit XML-ként",
        "no_summary": "nincs felismert összegző a kimenetben",
        "from_output": "a darabszám a kimenet összegzőjéből",
        "cached": "teszt-task cache-ből: {tasks} — a tesztek NEM futottak",
        "exit_vs_count": "a kilépési kód 0, de a darabszám {failed} bukást mutat",
        "timeout": "időtúllépés ({sec} s)",
        "bad_task": ("HIBA: a --task értéke PONTOSAN egy task-azonosító legyen "
                     "(`T012`, `T030a`, `TREG1`, `TFV02`), nem: {task!r}"),
        "no_cmd": "HIBA: hiányzik a parancs — a `--` után add meg a [CHECK] parancsot szó szerint.",
        "write_err": "HIBA: nem írható: {path} ({err})",
        "row": "Naplósor ({path}):",
        "verdict": "VERDICT: {v} (exit {code}) — {task}, kimenet: {log}",
        "tail": "A kimenet vége ({n} sor):",
    },
    "en": {
        "title": "# `[CHECK]` run log",
        "intro": "_(Append-only. Written by 06-implement, per task. 07/09 do not write into it.)_",
        "header": "| Time | Task | Attempt | Mode | Command | Result |",
        "mode_normal": "normal",
        "mode_loop": "validate-loop",
        "log": "log",
        "no_counts": "counts not readable",
        "no_file": "no file matches `{glob}`",
        "stale": ("the files of `{glob}` are older than the run start — probably a "
                  "cached run, the tests did not run"),
        "unparsable": "the files of `{glob}` cannot be read as JUnit XML",
        "no_summary": "no recognised summary in the output",
        "from_output": "counts from the output summary",
        "cached": "test task from cache: {tasks} — the tests did NOT run",
        "exit_vs_count": "exit code 0, but the counts show {failed} failure(s)",
        "timeout": "timeout ({sec} s)",
        "bad_task": ("ERROR: --task must be EXACTLY one task id "
                     "(`T012`, `T030a`, `TREG1`, `TFV02`), not: {task!r}"),
        "no_cmd": "ERROR: the command is missing — give the [CHECK] command verbatim after `--`.",
        "write_err": "ERROR: cannot write: {path} ({err})",
        "row": "Log row ({path}):",
        "verdict": "VERDICT: {v} (exit {code}) — {task}, output: {log}",
        "tail": "End of the output ({n} lines):",
    },
}


def _lang():
    try:
        from lang_keys import load_keys
        return load_keys().get("lang") or "hu"
    except (ImportError, SystemExit, OSError, ValueError):
        return "hu"


LANG = _lang()


def msg(key, **kw):
    text = _MSG.get(LANG, _MSG["hu"])[key]
    return text.format(**kw) if kw else text


def _notes_heading():
    try:
        from lang_keys import sec
        return sec("notes")
    except Exception:
        return "Megjegyzések" if LANG == "hu" else "Notes"


# ── a run-tests.py újrahasznosított részei (a fájlnévben kötőjel van) ────────

def _load_run_tests():
    try:
        spec = importlib.util.spec_from_file_location("_run_tests", _HERE / "run-tests.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception:
        return None


_RT = _load_run_tests()


def run_shell(cmd, cwd, timeout):
    if _RT is not None:
        return _RT.run_shell(cmd, cwd, timeout)
    import subprocess
    started = time.time()
    try:
        proc = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout)
        return proc.returncode, proc.stdout + proc.stderr, time.time() - started
    except subprocess.TimeoutExpired:
        return 124, f"TIMEOUT ({timeout}s)", time.time() - started


def parse_junit(path):
    """(passed, failed, skipped, [bukott nevek]) vagy None — a run-tests.py-é."""
    if _RT is not None:
        return _RT.parse_junit(path)
    import xml.etree.ElementTree as ET
    try:
        root = ET.parse(path).getroot()
    except Exception:
        return None
    suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
    tot = fail = skip = 0
    names = []
    for s in suites:
        tot += int(s.get("tests", 0) or 0)
        fail += int(s.get("failures", 0) or 0) + int(s.get("errors", 0) or 0)
        skip += int(s.get("skipped", 0) or 0)
        for c in s.iter("testcase"):
            if c.find("failure") is not None or c.find("error") is not None:
                names.append(c.get("name", ""))
    return max(tot - fail - skip, 0), fail, skip, names


# ── darabszám a kimenetből ───────────────────────────────────────────────────

ANSI_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def _count(text, word):
    m = re.search(r"(\d+)\s+" + word, text, re.IGNORECASE)
    return int(m.group(1)) if m else 0


def parse_output(output):
    """(passed, failed, skipped, [bukott nevek]) a kimenet összegzőjéből, vagy None.

    A konkrét futtatók összegző SORÁT keressük (az utolsót), mert a kimenet
    közepén álló „1 failed" egy teszt saját szövege is lehet."""
    text = ANSI_RE.sub("", output)
    lines = text.splitlines()

    # jest / vitest: `Tests:       1 failed, 2 skipped, 5 passed, 8 total`
    for line in reversed(lines):
        m = re.match(r"\s*Tests:?\s+(.*\d+\s+total.*)$", line)
        if m:
            s = m.group(1)
            return _count(s, "passed"), _count(s, "failed"), \
                _count(s, "skipped") + _count(s, "todo") + _count(s, "pending"), []

    # pytest: `==== 2 passed, 1 skipped in 0.12s ====` vagy -q alatt `2 passed, 1 skipped in 0.1s`
    for line in reversed(lines):
        if re.search(r"\d+\s+(passed|failed|skipped|errors?|xfailed|deselected)\b.*\bin\s+[\d.]+\s*s\b",
                     line) or \
                re.search(r"^=+ .*\d+\s+(passed|failed|skipped|errors?)\b.*=+$", line.strip()):
            failed_names = re.findall(r"^FAILED\s+(\S+)", text, re.MULTILINE)
            return (_count(line, "passed"),
                    _count(line, "failed") + _count(line, "errors?"),
                    _count(line, "skipped") + _count(line, "xfailed"),
                    failed_names)

    # Maven Surefire / JUnit konzol: az UTOLSÓ `Tests run: N, Failures: F, Errors: E, Skipped: S`
    runs = re.findall(r"Tests run:\s*(\d+),\s*Failures:\s*(\d+)(?:,\s*Errors:\s*(\d+))?"
                      r"(?:,\s*Skipped:\s*(\d+))?", text)
    if runs:
        tot, fail, err, skip = (int(x or 0) for x in runs[-1])
        failed = fail + err
        return max(tot - failed - skip, 0), failed, skip, []

    # JUnit Platform Console Launcher: `[  3 tests successful ]` / `[  1 tests failed ]`
    ok = re.search(r"\[\s*(\d+)\s+tests successful\s*\]", text)
    if ok:
        fl = re.search(r"\[\s*(\d+)\s+tests failed\s*\]", text)
        sk = re.search(r"\[\s*(\d+)\s+tests skipped\s*\]", text)
        return int(ok.group(1)), int(fl.group(1)) if fl else 0, int(sk.group(1)) if sk else 0, []

    # Gradle: `3 tests completed, 1 failed, 1 skipped`
    m = re.search(r"(\d+)\s+tests?\s+completed(?:,\s*(\d+)\s+failed)?(?:,\s*(\d+)\s+skipped)?", text)
    if m:
        tot, fail, skip = int(m.group(1)), int(m.group(2) or 0), int(m.group(3) or 0)
        names = re.findall(r"^(\S+ > .+?) FAILED\s*$", text, re.MULTILINE)
        return max(tot - fail - skip, 0), fail, skip, names

    # végül a run-tests.py általános olvasója (unittest, node:test `# pass N` stb.)
    if _RT is not None:
        got = _RT.parse_text(text)
        if got:
            return got
    m_pass = re.search(r"^#\s*pass\s+(\d+)", text, re.MULTILINE)
    if m_pass:
        m_fail = re.search(r"^#\s*fail\s+(\d+)", text, re.MULTILINE)
        m_skip = re.search(r"^#\s*skipped\s+(\d+)", text, re.MULTILINE)
        return int(m_pass.group(1)), int(m_fail.group(1)) if m_fail else 0, \
            int(m_skip.group(1)) if m_skip else 0, []
    return None


CACHED_RE = re.compile(r"^>\s*Task\s+(\S*test\S*)\s+(UP-TO-DATE|FROM-CACHE)\b",
                       re.IGNORECASE | re.MULTILINE)


def cached_test_tasks(output):
    """A cache-ből „lefutott" teszt-taskok (Gradle `> Task :test UP-TO-DATE`)."""
    return [f"{m.group(1)} {m.group(2)}" for m in CACHED_RE.finditer(ANSI_RE.sub("", output))]


def counts_from_files(pattern, started):
    """(eredmény vagy None, ok-kulcs vagy None) a `--result-file` mintából."""
    files = [Path(p) for p in glob.glob(pattern, recursive=True) if Path(p).is_file()]
    if not files:
        return None, "no_file"
    fresh = [p for p in files if p.stat().st_mtime >= started - MTIME_SLACK]
    if not fresh:
        return None, "stale"
    total = [0, 0, 0, []]
    parsed = 0
    for p in sorted(fresh):
        r = parse_junit(p)
        if r is None:
            continue
        parsed += 1
        for i in range(3):
            total[i] += r[i]
        total[3].extend(r[3])
    if not parsed:
        return None, "unparsable"
    return tuple(total), None


# ── a napló ──────────────────────────────────────────────────────────────────

def cell(text):
    """Egy táblacella tartalma: egy sorba, a `|` escape-elve."""
    return re.sub(r"\s*\n\s*", " ", text.strip()).replace("|", "\\|")


def code_cell(cmd):
    """A parancs backtickben; ha maga is tartalmaz backticket, dupla kerítéssel."""
    body = cell(cmd)
    return f"`` {body} ``" if "`" in body else f"`{body}`"


def evidence_path(log_dir, task):
    base = log_dir / f"check-{task}.log"
    if not base.exists():
        return base
    n = 2
    while (log_dir / f"check-{task}-{n}.log").exists():
        n += 1
    return log_dir / f"check-{task}-{n}.log"


def _rel(path):
    try:
        return Path(os.path.relpath(path, Path.cwd())).as_posix()
    except ValueError:
        return Path(path).as_posix()


def _cycle_name(log_path):
    for part in reversed(Path(log_path).resolve().parts):
        if part.startswith("cycle-"):
            return part
    return None


def table_rows(text):
    """A napló táblájának (sor-index, cellák) listája — csak a `Task` fejlécű tábláé."""
    lines = text.splitlines()
    out, in_table = [], False
    for i, line in enumerate(lines):
        if line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not in_table and "task" in [c.lower() for c in cells]:
                in_table = True
            if in_table:
                out.append((i, cells))
        elif in_table:
            break
    return out


def attempts_so_far(text, task):
    return sum(1 for _i, cells in table_rows(text)
               if len(cells) > 1 and cells[1].strip("`* ") == task)


def new_log_text(log_path):
    name = _cycle_name(log_path)
    title = msg("title") + (f" — {name}" if name else "")
    return (f"{title}\n\n{msg('intro')}\n\n{msg('header')}\n|---|---|---|---|---|---|\n"
            f"\n## {_notes_heading()}\n")


def insert_row(text, row):
    """A sor a tábla utolsó sora UTÁN kerül — a `## Megjegyzések` szekció elé."""
    lines = text.splitlines()
    rows = table_rows(text)
    if rows:
        at = rows[-1][0] + 1
        lines.insert(at, row)
    else:
        if lines and lines[-1].strip():
            lines.append("")
        lines += [msg("header"), "|---|---|---|---|---|---|", row]
    return "\n".join(lines) + "\n"


# ── main ─────────────────────────────────────────────────────────────────────

def join_command(parts):
    """A `--` utáni argumentumok egy shell-parancssorrá, idézve (a `run_shell` `shell=True`-val fut)."""
    if os.name == "nt":
        import subprocess
        return subprocess.list2cmdline(parts)
    import shlex
    return shlex.join(parts)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--" in argv:
        k = argv.index("--")
        own, cmd_parts = argv[:k], argv[k + 1:]
    else:
        own, cmd_parts = argv, []
    ap = argparse.ArgumentParser(description=doc(__doc__.split("\n")[0], "cla_doc"),
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--log", required=True)
    ap.add_argument("--task", required=True)
    ap.add_argument("--result-file")
    ap.add_argument("--mode", choices=["normal", "validate-loop"], default="normal")
    ap.add_argument("--attempt", type=int)
    ap.add_argument("--timeout", type=float)
    args = ap.parse_args(own)          # rossz kapcsoló → argparse exit 2

    if not TASK_ID_FULL.fullmatch(args.task) or len(TASK_ID_RE.findall(args.task)) != 1:
        print(msg("bad_task", task=args.task), file=sys.stderr)
        return 2
    # egyetlen argumentum = a parancs szó szerint (idézve adták át); több = idézve fűzzük össze,
    # hogy egy szóközös argumentum (`python3 -c "import x; …"`) egyben maradjon
    command = cmd_parts[0] if len(cmd_parts) == 1 else join_command(cmd_parts)
    if not command.strip():
        print(msg("no_cmd"), file=sys.stderr)
        return 2

    log_path = Path(args.log)
    log_dir = log_path.parent
    try:
        log_dir.mkdir(parents=True, exist_ok=True)
    except OSError as e:
        print(msg("write_err", path=log_dir, err=e), file=sys.stderr)
        return 1

    started = time.time()
    stamp = datetime.fromtimestamp(started).strftime("%Y-%m-%d %H:%M")
    code, output, elapsed = run_shell(command, os.getcwd(), args.timeout)

    # a darabszám AZONNAL a futás után — mielőtt bármi más írhatna a fájlokba
    counts, reason, notes = None, None, []
    if args.result_file:
        counts, reason = counts_from_files(args.result_file, started)
        if reason:
            notes.append(msg(reason, glob=args.result_file))
    if counts is None:
        counts = parse_output(output)
        if counts is not None and args.result_file:
            notes.append(msg("from_output"))
        elif counts is None:
            notes.append(msg("no_summary"))
    cached = cached_test_tasks(output)
    if cached:
        notes.append(msg("cached", tasks=", ".join(cached)))
    if code == 124 and args.timeout:
        notes.append(msg("timeout", sec=int(args.timeout)))
    if counts is not None and code == 0 and counts[1] > 0:
        notes.append(msg("exit_vs_count", failed=counts[1]))

    evidence = evidence_path(log_dir, args.task)
    try:
        evidence.write_text(
            f"$ {command}\n# cwd: {os.getcwd()}\n# start: "
            f"{datetime.fromtimestamp(started).isoformat(timespec='seconds')}\n"
            f"# exit: {code} ({elapsed:.1f} s)\n\n{output}", encoding="utf-8")
    except OSError as e:
        print(msg("write_err", path=evidence, err=e), file=sys.stderr)
        return 1

    passed = code == 0
    parts = [("✓" if passed else "✗") + " " +
             (f"{counts[0]} passed / {counts[1]} failed / {counts[2]} skipped"
              if counts is not None else msg("no_counts"))]
    parts.append(f"exit {code}")
    if counts is not None and counts[3]:
        names = counts[3][:3]
        more = f" (+{len(counts[3]) - 3})" if len(counts[3]) > 3 else ""
        parts.append(", ".join(f"`{n}`" for n in names) + more)
    parts.append(f"{msg('log')}: `{_rel(evidence)}`")
    if notes:
        parts.append("⚠ " + "; ".join(notes))
    result = " — ".join(cell(p) for p in parts)

    text = log_path.read_text(encoding="utf-8") if log_path.is_file() else new_log_text(log_path)
    attempt = args.attempt or attempts_so_far(text, args.task) + 1
    mode = msg("mode_loop") if args.mode == "validate-loop" else msg("mode_normal")
    row = f"| {stamp} | {args.task} | {attempt}/3 | {mode} | {code_cell(command)} | {result} |"
    try:
        log_path.write_text(insert_row(text, row), encoding="utf-8")
    except OSError as e:
        print(msg("write_err", path=log_path, err=e), file=sys.stderr)
        return 1

    if not passed:
        tail = output.rstrip().splitlines()[-40:]
        print(msg("tail", n=len(tail)))
        print("\n".join("  " + t for t in tail))
    print(msg("row", path=_rel(log_path)))
    print(row)
    print(msg("verdict", v="PASS" if passed else "FAIL", code=code, task=args.task,
              log=_rel(evidence)))
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    sys.exit(main())
