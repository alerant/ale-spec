#!/usr/bin/env python3
"""A gyakorló validálás körének futtatója — CSAK gyakorló telepítésben (`--training-mode`).

A gyakorló validálás percek alatt mutat meg mindent (tesztek, a `validate_scan` pont pluginjai,
kódreview, önjavítás a két kapuval, artefaktumok, `after_validate`). Az időt nem a gépidő viszi,
hanem a modell sok apró lépése; ez a script egy-egy hívással elvégzi a kör gépi részét, és a
modellnek csak a döntések maradnak (a review-ágens, a javító-ágens, a státuszok, a commit).

Alparancsok:
  run       a kör megnyitása és a gépi lépései: `round-log.py open`, az első körben a
            `before_validate` pont, a gyors tesztek, a `validate_scan` pont (gyors körben csak a
            bukott példány: `--only`), a review diffje (`review-diff.py`), a nehéz tesztek MINDEN
            körben (akkor is, ha a statikus réteg bukott, és a gyors körben is — így az utolsó kör
            eredménye teljes: erre néz a DoD-kapu és az `after_validate`, például a Testmo), a kihagyott kategóriák sorai, a DoD-, a tartalmi és a riport-kapu; minden
            lépés sora a riport lépés-táblájába kerül. A kör gépi adatai: `round-NN/training-round.json`.
  close     a kör lezárása a gépi adatokból és a review-ból (`code-review.md`): a megállapítások
            (`close.json`), `round-log.py close`, `failure-counter.py` (`--max-fixes 1`); bukott körnél
            javítható tétellel a munkalista (`validate-task.md`) is.
  fix-begin a javítás előtti pillanatkép (`write-scope-check.py --snapshot`).
  fix-end   a javítás utáni két kapu (`write-scope-check.py --compare`, `contract-guard.py`) és a
            javítás rögzítése (`round-log.py fix`, a `fix-items.json`-ból).
  accept    a gyakorló elfogadás: `training-accept.py` a nyitva maradt tételekkel,
            a riport végállapota (`PASS (gyakorló elfogadás)`).

Kilépő kódok: `run` — 0 a kör gépi része lefutott (a bukott tételeket a `close` dönti el) · 2 megállás
(nem gyakorló telepítés, egy pont `exit 2`-je, használati hiba) · 3 egy `mcp` / `agent` példány a
modellt hívja (a kimenet szerint, utána `run --after-scan`) · 4 környezeti hiba (`run-tests.py`
`exit 4`). `close` — 0 PASS · 1 javítás jön (a munkalista kész) · 3 gyakorló elfogadás jön.
`fix-end` — 0 tiszta · 1 a kapu visszaállítást kér (a kiírt fájlok). `accept` — 0.
"""
import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from lang_keys import st, ui  # noqa: E402
import training_banner  # noqa: E402

MAX_FIXES = 1
MAX_ROUNDS = 2
STATE = "training-round.json"
REVIEW_LINE_RE = re.compile(r"^\s*[-*]\s*\*\*((?:MF|SG|NH)-\d+)\*\*\s*[—–-]\s*(.*)$")
DOD_ROW_RE = re.compile(r"^\|\s*(DoD-[\w]+)\s*\|\s*(✓|✗|\?)\s*\|\s*(.*?)\s*\|\s*$")
ROUND_DIR_RE = re.compile(r"round-subdir:\s*(\S+)")


# ── közös ───────────────────────────────────────────────────────────────────────

def now():
    return time.strftime("%Y-%m-%d %H:%M")


def hhmm():
    return time.strftime("%H:%M")


def call(script, *args):
    """(exit kód, kimenet) — egy testvér-script futtatása."""
    p = subprocess.run([sys.executable, str(HERE / script), *[str(a) for a in args]], capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def tail(out, n=6):
    lines = [l for l in out.strip().splitlines() if l.strip()]
    return "\n".join("    " + l for l in lines[-n:])


def last_line(out):
    lines = [l.strip() for l in out.strip().splitlines() if l.strip()]
    return lines[-1] if lines else ""


def report(cycle, folder):
    return Path(cycle) / "test-report" / folder / "validation-report.md"


def round_dirs(cycle, folder):
    base = Path(cycle) / "test-report" / folder
    # csak a kör gépi adatát hordozó mappa kör: egy félbemaradt vagy ottmaradt mappa (például egy régi
    # `review-input/`, amelyet a saját `.gitignore`-ja miatt a `git clean` sem töröl) nem téveszti meg a `close`-t
    return sorted((d for d in base.glob("round-*") if d.is_dir() and (d / STATE).is_file()), key=lambda d: d.name)


def load(path, default=None):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def save(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main_branch():
    try:
        text = Path("conventions.md").read_text(encoding="utf-8")
    except OSError:
        return "main"
    from lang_keys import fld
    m = re.search(r"\*\*" + re.escape(fld("f_main_branch")) + r"[^*]*:\*\*\s*`?([\w./-]+)", text)
    return m.group(1) if m else "main"


class Round:
    """A nyitott kör lépés-sorai a riportba (`round-log.py step`)."""

    def __init__(self, cycle, folder, rd):
        self.report = report(cycle, folder)
        self.rd = Path(rd)
        self.rows = []

    def start(self, name, cmd):
        call("round-log.py", "step", self.report, "--start", "--step", f"{hhmm()}|{name}|{cmd}")
        return hhmm()

    def done(self, t, name, cmd, ok, text):
        mark = "✓" if ok else "✗"
        call("round-log.py", "step", self.report, "--step", f"{t}|{name}|{cmd}|{mark} {text}")
        self.rows.append({"step": name, "ok": ok, "text": text})
        print(f"  {mark} {name}: {text}")

    def skip(self, category, why):
        call("round-log.py", "step", self.report, "--skip-category", f"{category}|{why}")


def test_summary(rd, kinds):
    """(egy sor, a bukott tételek) a kör `results.json`-jából, a megadott típusú kategóriákra."""
    data = load(Path(rd) / "results.json", {}) or {}
    sums, failed = {}, []
    for r in data.get("results") or []:
        if r.get("tipus") not in kinds:
            continue
        c = sums.setdefault(r.get("kategoria"), [0, 0, 0])
        for i, k in enumerate(("passed", "failed", "skipped")):
            c[i] += int(r.get(k) or 0)
        if r.get("status") not in ("PASS", "SKIPPED"):
            names = r.get("failed_items") or [f"{r.get('kategoria')} ({r.get('status')})"]
            for n in names:
                failed.append({"id": str(n), "what": ui("trr_test_failed", category=r.get("kategoria")),
                               "fixer": "as-implement-fixer", "check": r.get("parancs") or ""})
    parts = [f"{k}: {v[0]}/{v[1]}/{v[2]}" for k, v in sums.items()]
    return ("; ".join(parts) or ui("trr_no_tests")), failed


def plugin_items(rd, point="validate_scan"):
    """(bukott példányok, tételek) a pont összegzéséből."""
    data = load(Path(rd) / "plugins" / point / "plugin-run-summary.json", {}) or {}
    bad, items = [], []
    for r in data.get("results") or []:
        if r.get("status") != "FAIL_FIXABLE":
            continue
        bad.append(r.get("instance"))
        for it in r.get("items") or []:
            items.append({"id": f"{r.get('instance')}: {it.get('id')}", "what": str(it.get("text") or ""),  # teljes: a javító ebből dolgozik
                          "fixer": "as-implement-fixer",
                          "check": f"plugin-run.py --point {point} --only {r.get('instance')}",
                          "evidence": r.get("out_dir") or ""})
    return bad, items


def generate_reports(rd):
    """A `conventions.md` `## Teszt-riportolás` táblájának riport-parancsai azokra a sorokra, amelyek
    kategóriája a körben futott (`*` = bármely) — ezt a teljes úton az `as-test-runner` tenné; a
    `{round}` a kör mappája. A kimenetet nem értékeli: a riport-kapu dönt. → (futott, bukott)."""
    import importlib.util
    try:
        spec = importlib.util.spec_from_file_location("rgc", HERE / "report-gate-check.py")
        rgc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(rgc)
        section = rgc.extract_section(Path("conventions.md").read_text(encoding="utf-8"))
        rows = rgc.parse_rows(section or [])
    except Exception:  # noqa: BLE001 — a kapu úgyis megmondja, mi hiányzik
        return 0, 0
    ran = {str(r.get("kategoria")).lower() for r in (load(Path(rd) / "results.json", {}) or {}).get("results") or []}
    done_n = bad = 0
    for _cat, cats, _tool, command, _artifact in rows:
        want = rgc.run_categories(cats) or {"*"}
        if not command or command.strip() in rgc.EMPTY_VALUES or not ("*" in want or want & ran):
            continue
        p = subprocess.run(command.replace("{round}", Path(rd).as_posix()), shell=True, capture_output=True,
                           text=True, encoding="utf-8", errors="replace")
        done_n += 1
        bad += p.returncode != 0
    return done_n, bad


def catch_up_missed(rnd):
    """Az elmaradt ciklus-szintű plugin-pontok pótlása (egy utólag bekötött példány, például a Testmo
    `cases` módja az `after_doc_sync`-en): a `plugin-run.py --check` ugyanezt ajánlja fel kézi
    parancsként; gyakorló módban a validálás első köre elvégzi, hogy az eredményeknek legyen mihez
    kötődniük. A bukás csak a lépés-sorban áll, a kört nem állítja meg."""
    import importlib.util
    try:
        import plugin_loader as pl
        spec = importlib.util.spec_from_file_location("plugin_run_mod", HERE / "plugin-run.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        root = pl.project_root()
        todo = [(i.name, point, cyc) for i in pl.instances(root) if i.enabled and not i.errors
                for point, cyc in mod.missed_points(root, i)]
    except Exception:  # noqa: BLE001 — a pótlás nem állíthatja meg a kört
        return
    for name, point, cyc in todo:
        cmd = f"plugin-run.py --point {point} --cycle-dir {cyc} --only {name}"
        t = rnd.start(ui("trr_step_catch_up"), cmd)
        rc, out = call("plugin-run.py", "--point", point, "--cycle-dir", cyc, "--only", name)
        rnd.done(t, ui("trr_step_catch_up"), cmd, rc == 0, last_line(out))

# ── run ─────────────────────────────────────────────────────────────────────────

def cycle_flow(cycle):
    """The cycle's flow, like `plugin-run.py`: `spec-plan.md` and no `plan.md` → `quick-flow`, otherwise `full`."""
    return "quick-flow" if (cycle / "spec-plan.md").is_file() and not (cycle / "plan.md").is_file() else "full"


def cmd_run(a):
    cycle, folder = Path(a.cycle), a.folder
    flow = cycle_flow(cycle)
    if a.flow and a.flow != flow:
        # the flow comes from the cycle; a contradicting switch is a wrong call, not a choice
        print(ui("trr_flow_mismatch", given=a.flow, flow=flow, cycle=a.cycle), file=sys.stderr)
        return 2
    a.flow = flow
    quick_flow = flow == "quick-flow"
    state_path = None
    if a.after_scan:
        rds = round_dirs(cycle, folder)
        if not rds:
            print(ui("ta_no_round", folder=folder), file=sys.stderr)
            return 2
        rd = rds[-1]
        state = load(rd / STATE, {}) or {}
    else:
        args = ["open", report(cycle, folder), "--type", a.type, "--timestamp", now(), "--folder", folder,
                "--trigger", a.trigger or ui("trr_trigger_first")]
        if a.revalidation:
            args += ["--revalidation", a.revalidation]
        rc, out = call("round-log.py", *args)
        m = ROUND_DIR_RE.search(out)
        if rc or not m:
            print(out.strip(), file=sys.stderr)
            return 2
        rd = Path(m.group(1))
        if not rd.is_absolute():
            rd = cycle / rd     # a `round-subdir:` a ciklus mappájához képest áll
        state = {"type": a.type, "flow": a.flow, "round": int(re.sub(r"\D", "", rd.name) or 0), "items": [],
                 "dod": [], "failed_instances": []}
    state_path = rd / STATE
    rnd = Round(cycle, folder, rd)
    print(ui("trr_round", round=rd.as_posix(), type=a.type))
    test_args = (["--table-source", "conventions"] + [x for c in a.category for x in ("--only", c)]
                 if quick_flow else [cycle / "plan.md", "--phase", st("phase_validate")])

    if not a.after_scan:
        # 0. az első kör: a `before_validate` pont
        if state["round"] == 1 and a.type == "full":
            rc, out = call("plugin-run.py", "--point", "before_validate", "--round-dir", rd)
            if rc == 2:
                print(out.strip())
                return 2
            if rc == 3:
                print(out.strip())
                print(ui("trr_model_call"))
                return 3
        # 0/b. az első kör: az elmaradt plugin-pontok pótlása (például a Testmo tesztesetei)
        if state["round"] == 1 and a.type == "full":
            catch_up_missed(rnd)
        # 1. a gyors tesztek
        cmd = "run-tests.py --type gyors"
        t = rnd.start(ui("trr_step_fast"), cmd)
        rc, out = call("run-tests.py", *test_args, "--round-dir", rd, "--type", "gyors")
        if rc == 4:
            rnd.done(t, ui("trr_step_fast"), cmd, False, ui("trr_env_error"))
            print(tail(out))
            save(state_path, state)
            return 4
        line, failed = test_summary(rd, ("gyors",))
        rnd.done(t, ui("trr_step_fast"), cmd, not failed, line)
        state["items"] += failed
        if a.type == "support":
            # segédkód-kör: csak a gyors tesztek (a termék nem változott)
            save(state_path, state)
            print(ui("trr_run_done", n=len(state["items"]), path=state_path.as_posix()))
            return 0
        # 2. a `validate_scan` pont (gyors körben csak a bukott példány)
        cmd = "plugin-run.py --point validate_scan" + "".join(f" --only {o}" for o in a.only)
        t = rnd.start(ui("trr_step_scan"), cmd)
        rc, out = call("plugin-run.py", "--point", "validate_scan", "--round-dir", rd,
                       *[x for o in a.only for x in ("--only", o)])
        if rc == 3:
            print(out.strip())
            print(ui("trr_model_call"))
            save(state_path, state)
            return 3
        if rc == 2:
            rnd.done(t, ui("trr_step_scan"), cmd, False, last_line(out))
            print(tail(out, 12))
            save(state_path, state)
            return 2
    else:
        cmd = "plugin-run.py --point validate_scan"
        t = hhmm()
    bad, items = plugin_items(rd)
    rnd.done(t, ui("trr_step_scan"), cmd, not items,
             ui("trr_scan_ok") if not items else ui("trr_scan_bad", n=len(items), inst=", ".join(bad)))
    state["items"] += items
    state["failed_instances"] = bad

    # 3. a review diffje (az ágenst a modell indítja)
    diff = rd / "review-input" / "review.diff"
    args = ["--target", main_branch(), "--out", diff]
    for ex in a.exclude:
        args += ["--exclude", ex]
    if a.type == "quick":
        prev = [d for d in round_dirs(cycle, folder) if d.name < rd.name]
        snap = load(prev[-1] / "scope-before.json", {}) if prev else {}
        since = (snap or {}).get("stash") or (snap or {}).get("head")
        if since:
            args += ["--since", since]
    rc, out = call("review-diff.py", *args)
    state["review_diff"] = diff.as_posix() if rc == 0 else None
    state["review_diff_line"] = last_line(out)

    # 4. a nehéz tesztek — gyakorló módban minden körben (a gyors körben is): az utolsó kör eredménye így
    # teljes — a DoD-kapu és az `after_validate` (például a Testmo-feltöltés) erre a körre néz
    if a.type in ("full", "quick"):
        cmd = "run-tests.py --type nehez --append"
        t = rnd.start(ui("trr_step_heavy"), cmd)
        rc, out = call("run-tests.py", *test_args, "--round-dir", rd, "--type", "nehez", "--append")
        if rc == 4:
            rnd.done(t, ui("trr_step_heavy"), cmd, False, ui("trr_env_error"))
            print(tail(out))
            save(state_path, state)
            return 4
        line, failed = test_summary(rd, ("nehez",))
        rnd.done(t, ui("trr_step_heavy"), cmd, not failed, line)
        state["items"] += failed
    for c in ("sandbox", "dev-deploy"):
        rnd.skip(c, ui("trr_skip_training"))

    # 5. a kapuk (a teljes úton)
    if not quick_flow:
        cmd = "dod-check.py --apply"
        t = rnd.start(ui("trr_step_dod"), cmd)
        rc, out = call("dod-check.py", cycle, "--round-dir", rd, "--apply")
        dod = []
        for l in out.splitlines():
            m = DOD_ROW_RE.match(l.strip())
            if m:
                dod.append({"id": m.group(1), "result": m.group(2), "reason": m.group(3)[:300]})
        if a.type == "quick":
            # a gyors kör a nehéz teszteket nem futtatja újra: amit egy korábbi kör bizonyított, az
            # bizonyított marad (különben a DoD a gyors körben visszaesne)
            proven = {}
            for d in round_dirs(cycle, folder):
                if d.name >= rd.name:
                    continue
                for x in (load(d / STATE, {}) or {}).get("dod") or []:
                    if x.get("result") == "✓":
                        proven[x["id"]] = d.name
            for x in dod:
                if x["result"] != "✓" and x["id"] in proven:
                    x["result"], x["reason"] = "✓", ui("trr_dod_earlier", round=proven[x["id"]])
        state["dod"] = dod
        bad_dod = [d for d in dod if d["result"] != "✓"]
        for d in bad_dod:
            # a DoD bizonyíték-tétel: a bukott teszt maga is tétel, a DoD-t kóddal nem lehet zöldre
            # javítani — nyitva marad, a körkorlát után a gyakorló elfogadás viszi
            state["items"].append({"id": d["id"], "what": d["reason"], "fixer": "as-implement-fixer",
                                   "check": "dod-check.py --apply", "unproven": True})
        ok_n = len(dod) - len(bad_dod)
        rnd.done(t, ui("trr_step_dod"), cmd, not bad_dod,
                 ui("trr_dod_line", ok=ok_n, n=len(dod), bad=", ".join(d["id"] for d in bad_dod) or "—"))
        cmd = "test-substance-check.py"
        t = rnd.start(ui("trr_step_substance"), cmd)
        rc, out = call("test-substance-check.py", cycle)
        if rc == 1:
            state["items"].append({"id": "TB1", "what": last_line(out), "fixer": "as-implement-fixer",
                                   "check": "test-substance-check.py"})
        rnd.done(t, ui("trr_step_substance"), cmd, rc == 0, ui("trr_ok") if rc == 0 else last_line(out))
        cmd = "report-gate-check.py"
        t = rnd.start(ui("trr_step_reports"), cmd)
        generate_reports(rd)
        rc, out = call("report-gate-check.py", "conventions.md", cycle, "--report-subdir",
                       f"test-report/{folder}/{rd.name}")
        if rc == 2:
            rnd.done(t, ui("trr_step_reports"), cmd, False, last_line(out))
            print(tail(out))
            save(state_path, state)
            return 2
        if rc == 1:
            state["items"].append({"id": "TR3", "what": last_line(out), "fixer": "as-implement-fixer",
                                   "check": "report-gate-check.py"})
        rnd.done(t, ui("trr_step_reports"), cmd, rc == 0, ui("trr_ok") if rc == 0 else last_line(out))
    call("round-log.py", "step", rnd.report, "--step",
         f"—|{ui('trr_step_test_review')}|—|{st('skipped')} — {ui('trr_skip_training')}")
    save(state_path, state)
    print(ui("trr_run_done", n=len(state["items"]), path=state_path.as_posix()))
    print(ui("trr_next_self_review" if quick_flow else "trr_next_review", diff=state.get("review_diff") or "—", line=state.get("review_diff_line") or "",
             review=(rd / "code-review.md").as_posix()))
    return 0


# ── close ───────────────────────────────────────────────────────────────────────

def review_items(rd):
    """[(id, súlyosság, szöveg)] a kör `code-review.md`-jéből."""
    try:
        text = (Path(rd) / "code-review.md").read_text(encoding="utf-8")
    except OSError:
        return None
    # A súlyossági szakaszok (`## Must fix` …) tételei számítanak; egy más szakaszban (a 2. kör „az előző kör
    # tételei” listája) álló tétel csak akkor, ha nem lezártként áll ott (`MF-01 — closed: …`).
    sev_heads = {"MF": st("must_fix").lower(), "SG": st("suggested").lower(), "NH": st("nice_to_have").lower()}
    closed_words = {st("finding_closed").lower(), "closed", "lezárva", "lezárt", "fixed", "javítva"}
    out, in_sev = [], True
    for l in text.splitlines():
        h = re.match(r"^#{2,3}\s+(.*)$", l)
        if h:
            title = h.group(1).strip().lower()
            in_sev = any(title.startswith(v) for v in sev_heads.values())
            continue
        m = REVIEW_LINE_RE.match(l)
        if not m:
            continue
        body = m.group(2).strip()
        if not in_sev and re.split(r"[\s:—–(,.]+", body.lower(), 1)[0] in closed_words:
            continue
        sev = {"MF": st("must_fix"), "SG": st("suggested"), "NH": st("nice_to_have")}[m.group(1)[:2]]
        out.append((m.group(1), sev, body[:400]))
    return out


def prev_open(cycle, folder, rd):
    prev = [d for d in round_dirs(cycle, folder) if d.name < Path(rd).name]
    if not prev:
        return {}
    data = load(prev[-1] / "close.json", {}) or {}
    out = {}
    for f in data.get("findings") or []:
        state = str(f.get("state") or "").strip().lower()
        if f.get("severity") == st("must_fix") and (not state or state.split(" ")[0] in (
                st("finding_new").lower(), st("finding_open").lower())):
            out[f["id"]] = f
    return out


def cmd_close(a):
    cycle, folder = Path(a.cycle), a.folder
    rds = round_dirs(cycle, folder)
    if not rds:
        print(ui("ta_no_round", folder=folder), file=sys.stderr)
        return 2
    rd = rds[-1]
    state = load(rd / STATE)
    if state is None:
        print(ui("trr_no_state", path=(rd / STATE).as_posix()), file=sys.stderr)
        return 2
    reviews = review_items(rd)
    findings, open_items = [], []
    for it in state.get("items") or []:
        findings.append({"id": it["id"], "severity": st("must_fix"), "what": it["what"] or it["id"]})
        open_items.append(it)
    for rid, sev, text in reviews or []:
        if sev == st("must_fix"):
            findings.append({"id": rid, "severity": sev, "what": text})
            open_items.append({"id": rid, "what": text, "fixer": "as-review-fixer",
                               "check": (rd / "code-review.md").as_posix()})
        else:
            findings.append({"id": rid, "severity": sev, "what": text,
                             "state": f"{st('finding_wontfix')} — {ui('trr_wontfix_training')}"})
    now_ids = {f["id"] for f in findings}
    for fid, f in prev_open(cycle, folder, rd).items():
        if fid not in now_ids:
            findings.append({"id": fid, "severity": st("must_fix"), "what": f.get("what") or fid,
                             "state": f"{st('finding_closed')} — {ui('trr_closed_now')}"})
    passed = not open_items
    rnum = state.get("round") or 0
    fixable = [it for it in open_items if not it.get("unproven")]
    # the training quick flow is one round without a fix: open items go to the training acceptance
    one_round = state.get("flow") == "quick-flow"
    if passed:
        decision = ui("trr_decision_pass")
    elif one_round and not a.no_fix:
        decision = ui("trr_decision_qf_once", n=len(open_items))
    elif rnum >= MAX_ROUNDS or a.no_fix:
        decision = ui("trr_decision_limit", n=len(open_items))
    elif not fixable:
        decision = ui("trr_decision_nofix", n=len(open_items))
    else:
        decision = ui("trr_decision_fix", n=len(fixable), rest=len(open_items) - len(fixable))
    if reviews is not None:
        mf = sum(1 for r in reviews if r[1] == st("must_fix"))
        call("round-log.py", "step", report(cycle, folder), "--step",
             f"{hhmm()}|{ui('trr_step_review')}|{ui('trr_self_reviewer') if one_round else 'as-reviewer'}|"
             f"{'✓' if not mf else '✗'} "
             + ui("trr_review_line", mf=mf, other=len(reviews) - mf))
    elif state.get("type") == "full":
        decision += " " + ui("trr_no_review")
    data = {"findings": findings, "dod": state.get("dod") or [], "decision": decision}
    save(rd / "close.json", data)
    ts = now()
    rc, out = call("round-log.py", "close", report(cycle, folder), "--result", "PASS" if passed else "FAIL",
                   "--timestamp", ts, "--findings-file", rd / "close.json", *(["--final", "PASS"] if passed else []))
    if rc:
        print(out.strip(), file=sys.stderr)
        return 2
    rtype = state.get("type") if state.get("type") in ("quick", "support") else "full"
    if passed:
        call("failure-counter.py", cycle, "--folder", folder, "--result", "PASS", "--round-type", rtype,
             "--max-fixes", str(MAX_FIXES), "--timestamp", ts)
        if rtype == "quick":
            call("training-accept.py", cycle, "--folder", folder, "--reason", ui("trr_accept_green_quick"),
                 "--timestamp", ts)
        print(ui("trr_close_pass", round=rd.name))
        print(commit_hint(cycle, folder))
        return 0
    fc_args = ["--result", "FAIL", "--round-type", rtype, "--max-fixes", str(MAX_FIXES), "--timestamp", ts,
               "--details", decision[:200]]
    for it in open_items:
        fc_args += ["--failed-item", it["id"]]
    fc, fc_out = call("failure-counter.py", cycle, "--folder", folder, *fc_args)
    if fc != 0 or rnum >= MAX_ROUNDS or not fixable or a.no_fix or one_round:
        save(rd / STATE, dict(state, open=[it["id"] for it in open_items]))
        print(ui("trr_close_accept", round=rd.name, n=len(open_items), ids=", ".join(i["id"] for i in open_items)))
        return 3
    write_worklist(rd, fixable, state)
    save(rd / STATE, dict(state, open=[it["id"] for it in open_items]))
    impl = [it["id"] for it in fixable if it["fixer"] == "as-implement-fixer"]
    rev = [it["id"] for it in fixable if it["fixer"] == "as-review-fixer"]
    only = "".join(f" --only {i}" for i in state.get("failed_instances") or [])
    print(ui("trr_close_fix", round=rd.name, worklist=(rd / "validate-task.md").as_posix(),
             impl=", ".join(impl) or "—", rev=", ".join(rev) or "—", only=only))
    print(ui("trr_fixer_prompt", worklist=(rd / "validate-task.md").as_posix(), round=rd.as_posix()))
    return 1


def write_worklist(rd, items, state):
    lines = [f"# {ui('trr_wl_title', round=Path(rd).name)}", "", ui("trr_wl_intro"), ""]
    for it in items:
        lines.append(f"- [ ] **{it['id']}** — fixer: `{it['fixer']}`")
        lines.append(f"  - {it['what']}")
        if it.get("evidence"):
            lines.append(f"  - {ui('trr_wl_evidence')}: `{it['evidence']}`")
        if it.get("check"):
            lines.append(f"  - {ui('trr_wl_check')}: `{it['check']}`")
    (Path(rd) / "validate-task.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


# ── fix-begin / fix-end ─────────────────────────────────────────────────────────

def last_round(cycle, folder):
    rds = round_dirs(cycle, folder)
    return rds[-1] if rds else None


def cmd_fix_begin(a):
    rd = last_round(a.cycle, a.folder)
    if rd is None:
        print(ui("ta_no_round", folder=a.folder), file=sys.stderr)
        return 2
    rc, out = call("write-scope-check.py", a.cycle, "--snapshot", rd / "scope-before.json")
    print(last_line(out))
    return 0 if rc == 0 else 2


def cmd_fix_end(a):
    rd = last_round(a.cycle, a.folder)
    if rd is None:
        print(ui("ta_no_round", folder=a.folder), file=sys.stderr)
        return 2
    rc1, out1 = call("write-scope-check.py", a.cycle, "--compare", rd / "scope-before.json", "--round-dir", rd,
                     "--json", rd / "scope-after.json")
    scope = (load(rd / "scope-after.json", {}) or {}).get("verdict") or ("CLEAN" if rc1 == 0 else "OUTSIDE")
    rc2, out2 = call("contract-guard.py", a.cycle, "--round-base", a.folder)
    contract = next((w for w in ("SUSPECT", "REVIEW", "CLEAN") if w in out2), "CLEAN" if rc2 == 0 else "SUSPECT")
    print(ui("trr_gates", scope=scope, contract=contract))
    if scope != "CLEAN":
        print(tail(out1, 10))
    if contract != "CLEAN":
        print(tail(out2, 10))
    items = rd / "fix-items.json"
    changed = [f for f in (load(rd / "scope-after.json", {}) or {}).get("changed") or []
               if not f.startswith("specs/")]
    data = load(items) if items.is_file() else None
    ids = [f["id"] for f in (load(rd / "close.json", {}) or {}).get("findings") or []]
    if a.fixed or data is None:
        data = {"items": [], "wontfix": []}
        for line in a.fixed:
            data["items"].append(parse_fixed(line, ids))
    for it in data.get("items") or []:
        it["id"] = match_id(it.get("id", ""), ids)
        if not it.get("files"):
            it["files"] = changed
    for it in data.get("wontfix") or []:
        it["id"] = match_id(it.get("id", ""), ids)
    if not data.get("items") and not data.get("wontfix"):
        # minden javító ESCALATION / KÉRDÉS sorral tért vissza: nincs javítás, nincs mit újrafuttatni
        print(ui("trr_nothing_fixed"))
        return 3
    save(items, data)
    # a javítás új (követetlen) fájljai a záró commithoz (`phase-commit.py --add`)
    rc0, out0 = call_git("ls-files", "--others", "--exclude-standard", "--", *changed) if changed else (0, "")
    state_path = rd / STATE
    st_ = load(state_path, {}) or {}
    st_["new_files"] = sorted(set(st_.get("new_files") or []) | {l.strip() for l in out0.splitlines() if l.strip()})
    save(state_path, st_)
    args = ["fix", report(a.cycle, a.folder), "--items-file", items, "--scope-json", rd / "scope-after.json",
            "--verdict", f"write-scope={scope};contract={contract}"]
    for f in a.fixer:
        args += ["--fixer", f]
    rc, out = call("round-log.py", *args)
    if rc:
        print(out.strip(), file=sys.stderr)
        return 2
    return 0 if scope == "CLEAN" and contract == "CLEAN" else 1


def _norm(x):
    return re.sub(r"[\s:`*]+", "", str(x or "")).lower()


def parse_fixed(line, ids):
    """Egy `FIXED: <id> | <mi változott> | <fájlok>` sor tételként. A javító nem mindig tartja a
    tagolást (`FIXED: 02-sonar-remote qg:new_coverage — bound …`): ilyenkor a sorban álló, a kör
    megállapításai közül a leghosszabb azonosító a tétel (a kettőspont és a szóköz eltérését tűrve), a
    maradék a leírás; a fájlokat a `fix-end` az írás-hatókör kapujából pótolja."""
    body = re.sub(r"^\s*[A-ZÁÉÍÓÖŐÚÜŰ]+\s*:\s*", "", str(line or "")).strip()
    parts = [x.strip() for x in body.split("|")]
    if len(parts) >= 2:
        files = [f.strip(" `") for f in re.split(r"[,\s]+", parts[2]) if f.strip(" `")] if len(parts) > 2 else []
        return {"id": parts[0], "what": parts[1] or parts[0], "files": files}
    nb = _norm(body)
    hits = sorted((i for i in ids if _norm(i) and nb.startswith(_norm(i))), key=len, reverse=True) \
        or sorted((i for i in ids if _norm(i) and _norm(i) in nb), key=len, reverse=True)
    if not hits:
        return {"id": body.split()[0] if body else "", "what": body, "files": []}
    fid = hits[0]
    rest = body
    # a leírás: az azonosító utáni rész (a sorban álló alakjától függetlenül)
    m = re.match(r"^\s*" + r"\W*".join(re.escape(ch) for ch in _norm(fid)) + r"\W*", body, re.I)
    if m:
        rest = body[m.end():]
    rest = re.sub(r"^[\s—–:\-|]+", "", rest).strip() or fid
    return {"id": fid, "what": rest, "files": []}


def match_id(given, ids):
    """A javító által írt azonosító a kör megállapításainak azonosítójához igazítva: pontos egyezés, vagy
    az egyetlen megállapítás, amelynek az elejét / egy részét adja (`02-sonar-remote` →
    `02-sonar-remote: qg:new_coverage`)."""
    g = str(given or "").strip().strip("`")
    if g in ids or not g:
        return g
    hits = [i for i in ids if i.startswith(g) or g in i]
    return hits[0] if len(hits) == 1 else g


def call_git(*args):
    p = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, p.stdout or ""


def commit_hint(cycle, folder):
    """A záró commit pontos parancsa: a javítás új fájljai `--add`-dal (a `phase-commit.py` csak a követett
    és a ciklus mappájában álló fájlokat veszi fel magától)."""
    new = []
    for d in round_dirs(cycle, folder):
        new += [f for f in (load(d / STATE, {}) or {}).get("new_files") or [] if f not in new]
    flow = (load(round_dirs(cycle, folder)[-1] / STATE, {}) or {}).get("flow") if round_dirs(cycle, folder) else None
    phase = "validate-quick-flow" if flow == "quick-flow" else "07"
    cmd = f"python3 {HERE.as_posix()}/phase-commit.py --phase {phase} --cycle {Path(cycle).as_posix()}"
    if folder != "validate":
        cmd += f" --folder {folder}"
    cmd += "".join(f" --add {f}" for f in new)
    return ui("trr_commit_hint", cmd=cmd)


# ── accept ──────────────────────────────────────────────────────────────────────

def cmd_accept(a):
    cycle, folder = Path(a.cycle), a.folder
    rd = last_round(cycle, folder)
    if rd is None:
        print(ui("ta_no_round", folder=folder), file=sys.stderr)
        return 2
    state = load(rd / STATE, {}) or {}
    ids = state.get("open") or []
    ts = now()
    args = [cycle, "--folder", folder, "--reason", ui("trr_accept_reason"), "--timestamp", ts]
    for i in ids:
        args += ["--item", i]
    rc, out = call("training-accept.py", *args)
    if rc:
        print(out.strip(), file=sys.stderr)
        return 2
    # a futás-naplóba nem kerül külön PASS: az elfogadás nem új kör (a kör-blokkok és a futások száma
    # egyezik), a végállapotot a riport fejléce és a `training-accept.json` mondja
    call("round-log.py", "final", report(cycle, folder), "--final", f"PASS ({ui('trr_accept_word')})",
         "--timestamp", ts)
    print(ui("trr_accepted", n=len(ids), ids=", ".join(ids) or "—"))
    print(commit_hint(cycle, folder))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=ui("trr_h_desc"))
    sub = ap.add_subparsers(dest="cmd", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("cycle")
    common.add_argument("--folder", default="validate")
    r = sub.add_parser("run", parents=[common])
    r.add_argument("--type", choices=("full", "quick", "support"), default="full")
    r.add_argument("--flow", choices=("full", "quick-flow"), default=None,
                   help=ui("trr_h_flow"))
    r.add_argument("--only", action="append", default=[])
    r.add_argument("--category", action="append", default=[])
    r.add_argument("--exclude", action="append", default=[])
    r.add_argument("--trigger", default="")
    r.add_argument("--revalidation", default="")
    r.add_argument("--after-scan", action="store_true")
    c = sub.add_parser("close", parents=[common])
    c.add_argument("--no-fix", action="store_true")
    sub.add_parser("fix-begin", parents=[common])
    fe = sub.add_parser("fix-end", parents=[common])
    fe.add_argument("--fixer", action="append", default=[])
    fe.add_argument("--fixed", action="append", default=[])
    sub.add_parser("accept", parents=[common])
    a = ap.parse_args(argv)
    if not training_banner.training_mode(HERE):
        print(ui("trr_not_training"), file=sys.stderr)
        return 2
    if not Path(a.cycle).is_dir():
        print(ui("mtg_no_cycle_dir", cycle=a.cycle), file=sys.stderr)
        return 2
    return {"run": cmd_run, "close": cmd_close, "fix-begin": cmd_fix_begin, "fix-end": cmd_fix_end,
            "accept": cmd_accept}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
