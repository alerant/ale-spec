#!/usr/bin/env python3
"""A PR körének determinisztikus segédje — a `ci-run-review-merge.sh` hívja,
LLM nélkül.

Miért kell: a PR körében a validálás ugyanaz a skill, mint a fejlesztő gépén
(az `as-validate`, quick-flow ciklusban az `as-validate-quick-flow`, a
`test-report/pr-validate/` mappába). Ami a skillen KÍVÜL történik — a kihagyás
döntése, a kör kimenetének besorolása a kilépő kódhoz, a PR-komment, a CI által
észlelt két megállás (merge-ütközés, a generált dokumentáció kapuja) hibaleírása
—, az mind gépiesen eldönthető, és a projekt nyelvén kell kiírni. A bash script
ezeket ide delegálja, hogy a szövegek a `lang-keys.json` `ui` kulcsaiból jöjjenek,
és a döntések egy helyen, próbálhatóan éljenek.

Alparancsok:

  skip <ciklus> --base <ref> [--write]
      A PR-kör kihagyásának feltétele. A helyi validálás (`test-report/validate/`)
      utolsó lezárt köre zöld TELJES kör, a `results.json`-ja tiszta munkafán
      készült (`dirty: false`), és a commitja
        (a) már tartalmazza a fő branch mostani csúcsát
            (`git merge-base --is-ancestor <ref> <commit>`), és
        (b) azóta nincs kódváltozás (`git diff --quiet <commit> HEAD -- .
            ':(exclude)specs/' ':(exclude)docs-generated/'`).
      exit 0 = kihagyható (`--write` mellett megírja a
      `test-report/pr-validate/skipped.md`-t a bizonyítékkal) · 1 = futnia kell
      (az ok a kimenetben) · 2 = használati hiba.

  verdict <ciklus> [--folder pr-validate] [--no-fix]
      A validálás kimenetének besorolása a bukás-számlálóból
      (`<mappa>/failure-counter.json`) és a legújabb hibaleírásból:
        VERDICT: PASS          → az utolsó futás zöld teljes kör (exit 0)
        VERDICT: EXHAUSTED     → elfogyott a három javítási kísérlet (exit 1)
        VERDICT: NO-FIX        → a hívó nem engedett javítást (`--no-fix`,
                                 forkos PR), és a kör bukott (exit 1)
        VERDICT: NOT-FIXABLE   → a hurok javítás nélkül állt meg, nem javítható
                                 esetben, vagy drift-javaslattal (a hibaleírás
                                 javasolt fázisa `drift-NN` — akkor is, ha a
                                 három kísérlet elfogyott) (exit 2)
        VERDICT: INCOMPLETE    → a validálás nem zárult le (nincs futás, vagy
                                 az utolsó futás nem zöld teljes kör és nem
                                 megállás) — emberi döntés kell (exit 2)
      További sorok: `fixes: N`, `reason: …`, `description: <út>`.

  comment <ciklus> --since <sha> --out <fájl> [--folder pr-validate] [--fork]
      A PR-komment szövege (markdown, a projekt nyelvén): az eredmény, a javítási
      kísérletek száma és a javított tételek, a `--since` óta módosított
      tesztfájlok, a bizonyíték mappái; megálláskor a hibaleírás „hogyan
      folytasd" része szó szerint. A `skipped.md` mellett a kihagyás ténye. A
      `--no-rounds` mellett (a validálás el sem indult) a körök sorai kimaradnak.
      Kiírja: `fixes: N` (a hívó ebből dönt az értesítésről).

  describe <ciklus> --kind ds22|merge-conflict|write-scope --details-file <fájl>
           [--folder pr-validate] [--base <ág>]
      A CI által észlelt megállás hibaleírása (`failed-validation-NN.md`) a
      sablon szerkezetével: a sorszámot a `failed-validation.py` szabálya adja,
      a szöveg a `ui` kulcsokból jön, a részletek (a kapu kimenete, az ütköző
      fájlok, a hatókörön kívüli útvonalak) a `--details-file`-ból. Kiírja:
      `path: <út>`.

  open-ds22 <ciklus> [--folder pr-validate]
      exit 0, ha a mappában áll nem lezárt, a generált dokumentáció kapujából
      született hibaleírás (akkor a kapu javítás nélkül is lefut, hogy
      lezárhassa) · 1 = nincs.

Kilépő kódok: lásd alparancsonként; 2 = használati hiba mindenhol.
"""
import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from lang_keys import fld, load_keys, st  # noqa: E402
import round_report as rr  # noqa: E402

FV_RE = re.compile(r"^failed-validation-(\d+)\.md$")
TEST_PATH_RE = re.compile(r"(^|/)(tests?|__tests__|spec|e2e)(/|$)|(^|/)test_[^/]*$|"
                          r"[._-](test|spec)s?\.[A-Za-z0-9]+$|Tests?\.[A-Za-z0-9]+$")


def ui(key, **kw):
    text = load_keys().get("ui", {}).get(key)
    if text is None:
        raise SystemExit(f"pr-round: hiányzó ui kulcs: {key} — telepítsd újra a projektet")
    return text.format(**kw) if kw else text


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M")


def git(*args, check=False):
    out = subprocess.run(["git", *args], capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    if check and out.returncode != 0:
        return None
    return out


# ── a kör adatai ─────────────────────────────────────────────────────────────
def last_closed_round(cycle, folder):
    path = rr.report_path(cycle, folder)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    closed = rr.closed_rounds(text)
    return closed[-1] if closed else None


def counter(cycle, folder):
    path = rr.counter_path(cycle, folder)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return [], {}
    return data.get("runs", []), data.get("limits", {})


def current_window(runs):
    """Az utolsó futás validálása: az előző zöld teljes kör / megállás / beépített drift
    utáni futások (a drift után a javítási kísérletek számlálója újraindul)."""
    start = 0
    for idx, run in enumerate(runs[:-1]):
        res = str(run.get("result", "")).upper()
        if res in ("STOP", "DRIFT") or (res == "PASS" and run.get("round_type") != "quick"):
            start = idx + 1
    return runs[start:]


def descriptions(cycle, folder):
    base = Path(cycle) / "test-report" / folder
    out = []
    if base.is_dir():
        for p in base.iterdir():
            m = FV_RE.match(p.name)
            if m and p.is_file():
                out.append((int(m.group(1)), p))
    return sorted(out)


def field_value(text, label):
    m = re.search(r"^\*\*" + re.escape(label) + r":\*\*[ \t]*(.*)$", text, re.MULTILINE)
    return m.group(1).strip() if m else None


def section(text, title):
    m = re.search(r"^## " + re.escape(title) + r"\s*$(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    return m.group(1).strip() if m else ""


def is_closed(text):
    status = field_value(text, fld("f_status")) or ""
    return status.lower().startswith(st("fv_closed").lower())


# ── skip ─────────────────────────────────────────────────────────────────────
def _deploy_affected(cycle):
    """A ciklus érinti-e a telepítést (a `run-tests.py` közös döntése) → az ok szövege, vagy ''."""
    import importlib.util
    path = Path(__file__).resolve().parent / "run-tests.py"
    try:
        spec = importlib.util.spec_from_file_location("_rt_skip", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        yes, why = mod.cycle_deploy_affected(cycle, "conventions.md")
    except Exception:          # noqa: BLE001 — a döntés hiánya nem akasztja meg a kihagyást
        return ""
    return why if yes else ""


def cmd_skip(args):
    cycle = Path(args.cycle)
    last = last_closed_round(cycle, "validate")
    if last is None:
        print("RUN: a helyi validálásnak nincs lezárt köre (test-report/validate/)")
        return 1
    if last["type"] != "full" or "pass" not in last["result"]:
        print(f"RUN: a helyi validálás utolsó lezárt köre (Kör {last['num']}) nem zöld teljes kör")
        return 1
    results = rr.round_dir(cycle, last["num"], "validate") / "results.json"
    try:
        data = json.loads(results.read_text(encoding="utf-8"))
    except Exception:
        print(f"RUN: a helyi kör results.json-ja nem olvasható ({results.as_posix()})")
        return 1
    commit = str(data.get("commit") or "").strip()
    if not commit:
        print("RUN: a helyi kör results.json-jában nincs commit mező")
        return 1
    # Telepítést érintő ciklusnál a kihagyás csak akkor érvényes, ha a helyi zöld teljes
    # kör próba-telepítése VALÓBAN lefutott — a `package-smoke`-kal helyettesített (vagy
    # kimondottan kimaradt) próba-telepítés nem fedi, amit a PR körének kell igazolnia.
    affected = _deploy_affected(cycle)
    if affected:
        sandbox = [e for e in data.get("results", []) if (e.get("kategoria") or "").lower() == "sandbox"]
        if not sandbox or sandbox[-1].get("status") != "PASS":
            how = (f"`{sandbox[-1].get('status')}` — {sandbox[-1].get('kimaradas') or ''}".rstrip(" —")
                   if sandbox else "nem futott")
            print(f"RUN: a ciklus a telepítést érinti ({affected}), de a helyi Kör {last['num']} "
                  f"próba-telepítése nem futott le zölden ({how}) — a PR körének kell kipróbálnia")
            return 1
    if data.get("dirty"):
        print(f"RUN: a helyi kör nem tiszta munkafán futott (dirty: true, {commit[:12]})")
        return 1
    if git("cat-file", "-e", f"{commit}^{{commit}}").returncode != 0:
        print(f"RUN: a helyi kör commitja ({commit[:12]}) nincs meg ebben a repóban")
        return 1
    base_sha = git("rev-parse", args.base, check=True)
    if base_sha is None:
        print(f"HIBA: a fő branch ref-je nem oldható fel: {args.base}", file=sys.stderr)
        return 2
    base_sha = base_sha.stdout.strip()
    if git("merge-base", "--is-ancestor", base_sha, commit).returncode != 0:
        print(f"RUN: a helyi kör commitja ({commit[:12]}) nem tartalmazza a fő branch "
              f"mostani csúcsát ({args.base} = {base_sha[:12]})")
        return 1
    diff = git("diff", "--quiet", commit, "HEAD", "--", ".",
               ":(exclude)specs/", ":(exclude)docs-generated/")
    if diff.returncode == 1:
        print(f"RUN: a helyi kör óta ({commit[:12]}) kódváltozás történt")
        return 1
    if diff.returncode != 0:
        print(f"HIBA: a git diff nem futott le: {diff.stderr.strip()}", file=sys.stderr)
        return 2
    print(f"SKIP: a helyi Kör {last['num']} ({commit[:12]}) zöld teljes kör, tartalmazza a fő "
          f"branch csúcsát ({args.base} = {base_sha[:12]}), és azóta nincs kódváltozás")
    if args.write:
        out = cycle / "test-report" / "pr-validate" / "skipped.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        rel_round = f"../validate/round-{last['num']:02d}/"
        lines = [
            f"# {ui('pr_skip_title', cycle=cycle.name)}", "",
            ui("pr_skip_text"), "",
            f"- **{ui('pr_skip_round')}:** `{rel_round}` — "
            f"[`validation-report.md`](../validate/validation-report.md)",
            f"- **{ui('pr_skip_commit')}:** `{commit}`",
            f"- **{ui('pr_skip_base')}:** `{args.base}` = `{base_sha}`",
            f"- **{ui('pr_skip_diff')}:** {ui('pr_skip_diff_none')}",
            f"- **{ui('pr_skip_time')}:** {now()}", "",
        ]
        out.write_text("\n".join(lines), encoding="utf-8")
        print(f"path: {out.as_posix()}")
    return 0


# ── verdict ──────────────────────────────────────────────────────────────────
def newest_description(cycle, folder):
    items = descriptions(cycle, folder)
    for _, p in reversed(items):
        text = p.read_text(encoding="utf-8")
        if not is_closed(text):
            return p, text
    return None, ""


def proposes_drift(text):
    """A hibaleírás javasolt fázisa egy drift (`drift-NN`)?"""
    m = re.search(r"^\*\*" + re.escape(fld("f_fv_phase")) + r":\*\*[ \t]*(.*)$", text or "", re.MULTILINE)
    return bool(m) and bool(re.search(r"\bdrift-\d{2}\b", m.group(1)))


def stop_reason(text):
    why = section(text, ui("fv_h_why"))
    first = next((l.strip() for l in why.splitlines() if l.strip()), "")
    return first


def classify(cycle, folder, no_fix):
    runs, limits = counter(cycle, folder)
    if not runs:
        return "INCOMPLETE", 2, 0, "a validálás egyetlen kört sem naplózott"
    last = runs[-1]
    res = str(last.get("result", "")).upper()
    window = current_window(runs)
    fails = sum(1 for r in window if str(r.get("result", "")).upper() == "FAIL")
    if res == "PASS" and last.get("round_type") != "quick":
        return "PASS", 0, fails, ""          # minden bukott kör után egy javítás jött
    if res == "STOP":
        # az utolsó bukott kör után már nem javítás, hanem a megállás jött
        fixes = max(fails - 1, 0)
        max_fixes = int(limits.get("max_fixes", 3) or 3)
        # A drift-javaslattal megállt kör emberi döntés (a tartalmi hibát a hurok a
        # kimerülés ELŐTT sorolja be) — akkor is, ha a három kísérlet elfogyott.
        _path, text = newest_description(cycle, folder)
        if proposes_drift(text):
            return "NOT-FIXABLE", 2, min(fixes, max_fixes), "drift-javaslat — emberi döntés kell"
        if fails > max_fixes:
            return "EXHAUSTED", 1, max_fixes, "elfogyott a három javítási kísérlet"
        if no_fix:
            return "NO-FIX", 1, 0, "a PR forkból érkezett, a hurok nem javíthatott"
        return "NOT-FIXABLE", 2, fixes, "nem javítható eset"
    return "INCOMPLETE", 2, max(fails - 1, 0), "a validálás nem zárult le (nincs zöld teljes kör, és megállás sem)"


def cmd_verdict(args):
    cycle = Path(args.cycle)
    verdict, code, fixes, reason = classify(cycle, args.folder, args.no_fix)
    path, text = newest_description(cycle, args.folder)
    if verdict != "PASS" and text:
        reason = stop_reason(text) or reason
    print(f"VERDICT: {verdict}")
    print(f"fixes: {fixes}")
    if reason:
        print(f"reason: {reason}")
    if path is not None:
        print(f"description: {path.as_posix()}")
    return code


# ── comment ──────────────────────────────────────────────────────────────────
def fixed_items(runs, fixes):
    """A javított tételek: az első `fixes` bukott kör tételei (az utolsó bukott kör
    után megálláskor már nem jött javítás)."""
    items = []
    fails = [r for r in (current_window(runs) if runs else [])
             if str(r.get("result", "")).upper() == "FAIL"]
    for r in fails[:fixes]:
        items.extend(r.get("failed_items", []))
    return list(dict.fromkeys(items))


def current_rounds(folder_dir, runs):
    """A mostani validálás kör-mappái: annyi utolsó `round-NN/`, ahány kör-bejegyzés
    (nem megállás) a számláló aktuális szakaszában áll."""
    rounds = sorted(p.name for p in folder_dir.glob("round-*") if p.is_dir())
    k = sum(1 for r in (current_window(runs) if runs else [])
            if str(r.get("result", "")).upper() != "STOP")
    return rounds[-k:] if k else rounds


def changed_tests(since):
    if not since:
        return []
    out = git("diff", "--name-only", since, "HEAD")
    if out.returncode != 0:
        return []
    return [p for p in out.stdout.splitlines() if p and TEST_PATH_RE.search(p)
            and not p.startswith("specs/")]


def cmd_comment(args):
    cycle = Path(args.cycle)
    folder_dir = cycle / "test-report" / args.folder
    lines = []
    skipped = folder_dir / "skipped.md"
    if skipped.exists() and not rr.counter_path(cycle, args.folder).exists():
        lines += [f"### {ui('pr_c_title_skipped')}", "",
                  ui("pr_c_skipped", path=skipped.as_posix())]
        Path(args.out).write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("fixes: 0")
        return 0
    verdict, _, fixes, reason = classify(cycle, args.folder, args.fork)
    runs, _ = counter(cycle, args.folder)
    path, text = newest_description(cycle, args.folder)
    if verdict == "PASS" and path is not None:
        verdict = "STOPPED-AFTER"     # zöld validálás, de a CI egy későbbi kapuja megállt
    title = {"PASS": "pr_c_title_pass", "EXHAUSTED": "pr_c_title_fail",
             "NO-FIX": "pr_c_title_fail"}.get(verdict, "pr_c_title_stop")
    lines += [f"### {ui(title)}", ""]
    if args.fork:
        lines += [ui("pr_c_fork"), ""]
    none = ui("pr_c_none")
    if not args.no_rounds:
        items = fixed_items(runs, fixes) if fixes else []
        tests = changed_tests(args.since)
        rounds = current_rounds(folder_dir, runs)
        lines.append(f"- {ui('pr_c_fixes', n=fixes)}")
        lines.append(f"- {ui('pr_c_fixed_items', items=', '.join(f'`{i}`' for i in items) or none)}")
        lines.append(f"- {ui('pr_c_tests', files=', '.join(f'`{t}`' for t in tests) or none)}")
        lines.append(f"- {ui('pr_c_evidence', paths=', '.join(f'`{(folder_dir / r).as_posix()}/`' for r in rounds) or none)}")
    if fixes and not args.no_rounds and verdict in ("PASS", "STOPPED-AFTER"):
        lines += ["", ui("pr_c_pull")]     # csak ha a javító commit tényleg felkerült
    if verdict != "PASS":
        reason = stop_reason(text) if text else ""
        if not reason and verdict == "INCOMPLETE":
            # nincs hibaleírás: az ok a kör állapotából jön, nem a leírásból
            reason = ui("pr_c_reason_none" if not runs else "pr_c_reason_open")
        if reason:
            lines += ["", ui("pr_c_reason", reason=reason)]
        if path is not None:
            how = section(text, ui("fv_h_how"))
            lines += ["", ui("pr_c_continue", path=path.as_posix()), "", how]
    Path(args.out).write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"fixes: {fixes}")
    return 0


# ── describe ─────────────────────────────────────────────────────────────────
def next_number(cycle, folder):
    items = descriptions(cycle, folder)
    return (items[-1][0] if items else 0) + 1, (items[-1][1] if items else None)


def cmd_describe(args):
    cycle = Path(args.cycle)
    try:
        details = Path(args.details_file).read_text(encoding="utf-8").rstrip()
    except OSError as exc:
        print(f"HIBA: a részletek fájlja nem olvasható: {exc}", file=sys.stderr)
        return 2
    n, prev = next_number(cycle, args.folder)
    folder_dir = cycle / "test-report" / args.folder
    folder_dir.mkdir(parents=True, exist_ok=True)
    path = folder_dir / f"failed-validation-{n:02d}.md"
    rel = path.as_posix()
    if args.kind == "ds22":
        check, phase = ui("fv_check_ds22"), "`08`"
        what, why, tried = ui("fv_ds22_what"), ui("fv_ds22_why"), ui("fv_ds22_tried")
        phase_text, how_text = ui("fv_ds22_phase"), ui("fv_ds22_how")
        command = f"/as-doc-sync input: @{rel}"
        evidence = "`docs-generated/`"
    elif args.kind == "write-scope":
        check, phase = ui("fv_check_pr"), ui("fv_ws_phase")
        what, why, tried = ui("fv_ws_what"), ui("fv_ws_why"), ui("fv_ws_tried")
        phase_text, how_text = ui("fv_ws_phase_text"), ui("fv_ws_how")
        command = f"/as-validate input: @{cycle.as_posix()}"
        evidence = f"`{(Path('test-report') / args.folder).as_posix()}/`"
    else:
        base = args.base or "main"
        check, phase = ui("fv_check_pr"), ui("fv_mc_phase")
        what, why, tried = ui("fv_mc_what", base=base), ui("fv_mc_why"), ui("fv_mc_tried")
        phase_text, how_text = ui("fv_mc_phase_text"), ui("fv_mc_how")
        command = f"git fetch origin && git merge origin/{base}"
        evidence = f"`{(Path('test-report') / args.folder).as_posix()}/`"
    cause_ref = (f"`{Path(args.details_file).as_posix()}`" if getattr(args, "details_file", None)
                 else evidence)
    prev_txt = "—"
    if prev is not None and not is_closed(prev.read_text(encoding="utf-8")):
        prev_txt = f"`{prev.name}`"
    lines = [
        f"# {ui('fv_title', n=f'{n:02d}', cycle=cycle.name)}", "",
        f"**{fld('f_status')}:** {st('fv_open')}",
        f"**{ui('fv_check')}:** {check}",
        f"**{ui('fv_evidence')}:** {evidence}",
        f"**{fld('f_fv_phase')}:** {phase}",
        # a gépi leírás oka mindig ellenőrzött: a kapu / a git kimenete a bizonyíték
        f"**{fld('f_fv_cause')}:** {st('fv_cause_verified')}",
        f"**{fld('f_fv_check_method')}:** {cause_ref}",
        f"**{ui('fv_predecessor')}:** {prev_txt}",
        *([f"**{fld('f_fv_prior_cause')}:** {st('fv_prior_unexamined')}"] if prev_txt != "—" else []),
        f"**{ui('fv_created')}:** {now()}", "",
        f"## {ui('fv_h_what')}", "", what, "", "```text", details, "```", "",
        f"## {ui('fv_h_why')}", "", why, "",
        f"## {ui('fv_h_tried')}", "", tried, "",
        f"## {ui('fv_h_phase')}", "", phase_text, "",
        f"## {ui('fv_h_how')}", "", "```", command, "```", how_text, "",
        f"## {ui('fv_h_close')}", "", ui("fv_close_text"), "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"path: {rel}")
    return 0


def cmd_open_ds22(args):
    marker = ui("fv_check_ds22")
    for _, p in descriptions(Path(args.cycle), args.folder):
        text = p.read_text(encoding="utf-8")
        if field_value(text, ui("fv_check")) == marker and not is_closed(text):
            print(f"nyitott: {p.as_posix()}")
            return 0
    print("nincs nem lezárt, a generált dokumentáció kapujából született hibaleírás")
    return 1


def _force_utf8_output():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def main():
    _force_utf8_output()
    ap = argparse.ArgumentParser(description="A PR körének determinisztikus segédje.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("skip")
    sp.add_argument("cycle")
    sp.add_argument("--base", required=True, help="a fő branch ref-je, pl. origin/main")
    sp.add_argument("--write", action="store_true", help="kihagyáskor a skipped.md megírása")
    sp.set_defaults(func=cmd_skip)
    sp = sub.add_parser("verdict")
    sp.add_argument("cycle")
    sp.add_argument("--folder", default="pr-validate")
    sp.add_argument("--no-fix", action="store_true", help="a hívó nem engedett javítást")
    sp.set_defaults(func=cmd_verdict)
    sp = sub.add_parser("comment")
    sp.add_argument("cycle")
    sp.add_argument("--folder", default="pr-validate")
    sp.add_argument("--since", default="", help="a validálás előtti HEAD (a tesztfájl-diffhez)")
    sp.add_argument("--out", required=True)
    sp.add_argument("--fork", action="store_true")
    sp.add_argument("--no-rounds", action="store_true",
                    help="a validálás el sem indult (pl. merge-ütközés): a körök sorai kimaradnak")
    sp.set_defaults(func=cmd_comment)
    sp = sub.add_parser("describe")
    sp.add_argument("cycle")
    sp.add_argument("--kind", required=True, choices=["ds22", "merge-conflict", "write-scope"])
    sp.add_argument("--details-file", required=True)
    sp.add_argument("--folder", default="pr-validate")
    sp.add_argument("--base", default="")
    sp.set_defaults(func=cmd_describe)
    sp = sub.add_parser("open-ds22")
    sp.add_argument("cycle")
    sp.add_argument("--folder", default="pr-validate")
    sp.set_defaults(func=cmd_open_ds22)
    args = ap.parse_args()
    if not Path(args.cycle).is_dir():
        print(f"HIBA: nincs ilyen ciklusmappa: {args.cycle}", file=sys.stderr)
        return 2
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
