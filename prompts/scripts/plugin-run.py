#!/usr/bin/env python3
"""A pont-futtató: egy pont bekötött plugin-példányainak futtatása, sorrendben, és a pont
következménye — egy forrásból, a fejlesztő gépén és a központi CI-ben is.

Egy ponton (pl. `validate_scan`) tetszőleges számú példány fut, a configjuk `priority`-je
szerint (a kisebb előbb, alap 10; egyenlőnél a példány neve), majd a pont takarításai
(`teardown`, ugyanígy rendezve). A futtató minden példánynak megírja a bemenetét
(`<out_dir>/input.json`), és a választ (`<out_dir>/result.json`) a szerződéshez méri: az
érvénytelen válasz `FAIL_FATAL`.

**A típusok.** A `command` példányt a futtató maga indítja (`run.py`, a példány `timeout`-
jával; a túllépés `FAIL_FATAL`). Az `mcp` / `agent` példányt a modell hívja: a futtató az
első ilyennél megáll (`exit 3`), kiírja, kit kell hívni (a belépési pont, a példány
`instructions.md`-je, a bemenet, a válasz helye; az `agent`-nél az alágens neve), és a
modell a hívás után `--resume`-mal folytatja — így a `priority`-sorrend típustól függetlenül
pontos. A futás állapota a pont mappájában áll (`plugin-run.json`), egy megszakadt munkamenet
után is folytatható. `--no-model` mellett (a CI shell-lépése) az `mcp` / `agent` példány
`SKIPPED` („no model in this context”).

**A pont mappája** (az `out_dir` a pont rögzített tulajdonsága, a projekt gyökeréhez képest):

  before_validate / validate_scan / after_validate   <round-dir>/plugins/<pont>/<példány>/
  after_merge_deploy_test                            <ciklus>/test-report/merge-deploy-test/plugins/<példány>/
  after_create_pr                                    <ciklus>/test-report/create-pr/plugins/<példány>/
  after_merge                                        <ciklus>/test-report/merge/plugins/<példány>/

A takarítás a példány mappájának `teardown/` almappájába ír. A 09-es pontok mappája elrejti magát
a git elől (`.gitignore` = `*`): a fázis a pont után már nem commitol.

**A következmény** (a pont adja, nem a plugin):

  before_validate          FAIL_* → exit 2 (a validálás nem indul, ember dönt)
  validate_scan            FAIL_FATAL → exit 2; FAIL_FIXABLE → exit 1 (a javító hurok), a tételek
                           `failure-counter --failed-item: "<példány>: <id>"` sorokban
  after_validate           FAIL_* → exit 2 (a validálás nem zárul PASS-szal)
  a 09-es `after` pontok   FAIL_* → figyelmeztető sor, exit 0
  `--stopped` (a fázis megállás-ága) és a takarítás: FAIL_* → figyelmeztető sor, exit 0

Egy pont egy mappában egyszer fut: a kész pont újrahívása a rögzített eredményt adja.

Használat:

  plugin-run.py --point <pont> (--round-dir <kör> | --cycle-dir <ciklus>) [--stopped] [--no-model]
  plugin-run.py --point <pont> … --resume       # a modell hívása után: a válasz ellenőrzése, tovább
  plugin-run.py --point <pont> … --teardown     # csak a pont takarításai
  plugin-run.py --point validate_scan … --only <példány>   # a gyors kör: csak a bukott példány
  plugin-run.py --preflight [--points <p1,p2>]  # a bekapcsolt `command` példányok `check`-je
  plugin-run.py --check <példány>               # egy példány `check`-je (az `/as-project-setup`)

Kilépő kód: 0 = tovább · 1 = javítható tételek (`validate_scan`) · 2 = megállás (ember dönt;
a hiba megnevezésével) · 3 = a modellnek egy `mcp` / `agent` példányt kell hívnia, utána
`--resume`.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
from lang_keys import fld, ui  # noqa: E402
import plugin_loader as pl  # noqa: E402

STATE = "plugin-run.json"
VALIDATE_POINTS = ("before_validate", "validate_scan", "after_validate")
PHASE_DIRS = {"after_merge_deploy_test": "merge-deploy-test", "after_create_pr": "create-pr",
              "after_merge": "merge"}
NINE_POINTS = tuple(PHASE_DIRS)
CI_POINTS = ("before_validate", "validate_scan", "after_validate", "after_merge")
SUBAGENTS = ("low", "medium", "high")
CONTINUE, FIXABLE, STOP, CALL = 0, 1, 2, 3


# ── a környezet ─────────────────────────────────────────────────────────────────

def git(root, *args):
    try:
        r = subprocess.run(["git", *args], cwd=str(root), capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def main_branch(root):
    conv = Path(root) / "conventions.md"
    try:
        text = conv.read_text(encoding="utf-8")
    except OSError:
        return "main"
    m = re.search(r"\*\*" + re.escape(fld("f_main_branch")) + r"[^*]*:\*\*\s*`?([\w./-]+)", text)
    return m.group(1) if m else "main"


def cycle_info(root, cycle_dir, round_dir, point, target):
    rel = Path(os.path.relpath(Path(cycle_dir).resolve(), root)).as_posix() if cycle_dir else None
    head = git(root, "rev-parse", "HEAD")
    base = None
    for ref in ([target] if target else []) + [f"origin/{main_branch(root)}", main_branch(root)]:
        base = git(root, "merge-base", ref, "HEAD")
        if base:
            break
    info = {"id": pl.cycle_token(cycle_dir or "", round_dir or ""), "dir": rel,
            "base_commit": base, "head_commit": head}
    if point == "validate_scan" and round_dir:
        m = re.search(r"round-0*(\d+)", Path(round_dir).name)
        info["round"] = {"number": int(m.group(1)) if m else None,
                         "dir": Path(os.path.relpath(Path(round_dir).resolve(), root)).as_posix()}
    return info


def point_dir(args, root):
    """A pont mappája (abszolút) és a ciklus mappája; hibánál `SystemExit(2)`."""
    point = args.point
    if point in VALIDATE_POINTS:
        if not args.round_dir:
            die(ui("plr_need_round_dir", point=point))
        rd = Path(args.round_dir)
        rd = rd if rd.is_absolute() else root / rd
        cycle = Path(args.cycle_dir) if args.cycle_dir else rd.parent.parent.parent
        return rd / "plugins" / point, (cycle if cycle.is_absolute() else root / cycle), rd
    if point in NINE_POINTS:
        if not args.cycle_dir:
            die(ui("plr_need_cycle_dir", point=point))
        cd = Path(args.cycle_dir)
        cd = cd if cd.is_absolute() else root / cd
        return cd / "test-report" / PHASE_DIRS[point] / "plugins", cd, None
    die(ui("plr_point_not_runnable", point=point, valid=", ".join(pl.IMPLEMENTED)))


def die(msg, code=STOP):
    print(msg, file=sys.stderr)
    raise SystemExit(code)


def rel(path, root):
    try:
        return Path(path).resolve().relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        return Path(os.path.relpath(Path(path).resolve(), Path(root).resolve())).as_posix()


# ── egy példány bemenete és futása ──────────────────────────────────────────────

def write_input(inst, action, out_dir, root, point=None, cycle=None):
    out_dir.mkdir(parents=True, exist_ok=True)
    stale = out_dir / pl.RESULT_NAME
    if stale.exists():
        stale.unlink()
    data = {"contract": pl.CONTRACT,
            "plugin": {"name": inst.name, "code": inst.code.name, "type": inst.code.type,
                       "version": inst.code.version},
            "action": action, "project_root": Path(root).resolve().as_posix(),
            "out_dir": rel(out_dir, root), "code_dir": inst.code.dir.resolve().as_posix()}
    if point:
        data["point"] = {"phase": pl.PHASE_OF.get(point), "name": point}
    if cycle:
        data["cycle"] = cycle
    path = out_dir / "input.json"
    pl.write_json(path, data)
    return path


def agent_inputs(out_dir, root, cycle):
    """Az `agent` példány előre megírt bemenetei: a ciklus diffje és a változott fájlok."""
    d = out_dir / "input"
    d.mkdir(parents=True, exist_ok=True)
    base, head = (cycle or {}).get("base_commit"), (cycle or {}).get("head_commit")
    diff = names = ""
    if base and head:
        diff = git(root, "diff", f"{base}..{head}") or ""
        names = git(root, "diff", "--name-only", f"{base}..{head}") or ""
    (d / "diff.patch").write_text(diff + ("\n" if diff else ""), encoding="utf-8")
    (d / "changed-files.txt").write_text(names + ("\n" if names else ""), encoding="utf-8")


def run_one(inst, action, out_dir, root, point, cycle):
    """Egy `command` példány: (válasz, kimenet)."""
    inp = write_input(inst, action, out_dir, root, point, cycle)
    code, output = pl.run_command(inst.code, inp, root, inst.timeout)
    (out_dir / "plugin.log").write_text(output, encoding="utf-8")
    if code is None:
        return pl.fatal(ui("plr_timeout", name=inst.name, timeout=inst.timeout)), output
    data, problem = pl.check_result(out_dir / pl.RESULT_NAME, out_dir)
    if problem:
        why = problem + (ui("plr_exit_code", code=code) if code else "")
        return pl.fatal(ui("plr_invalid_answer", name=inst.name, why=why)), output
    return data, output


def subagent(inst):
    """Az `agent` példány alágense (`as-plugin-agent-<szint>`); None, ha a szint hiányzik."""
    level = ((inst.config.get("plugin_settings") or {}).get("subagent") or "").strip().lower()
    return f"as-plugin-agent-{level}" if level in SUBAGENTS else None


# ── a pont futása ───────────────────────────────────────────────────────────────

def load_state(pdir):
    try:
        return json.loads((pdir / STATE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def save_state(pdir, state):
    pl.write_json(pdir / STATE, state)


def plan(insts, point, teardown_only, only=()):
    out = []
    if not teardown_only:
        out += [{"instance": i.name, "kind": "run"} for i in pl.bound(insts, point, "run")
                if not only or i.name in only]
    if point in pl.TEARDOWN_IMPLEMENTED and not only:
        out += [{"instance": i.name, "kind": "teardown"} for i in pl.bound(insts, point, "teardown")]
    return out


def resume_cmd(args):
    parts = [f"python3 {Path(__file__).resolve().parent.as_posix()}/plugin-run.py", "--point", args.point]
    for flag, val in (("--round-dir", args.round_dir), ("--cycle-dir", args.cycle_dir), ("--target", args.target)):
        if val:
            parts += [flag, val]
    for flag, on in (("--stopped", args.stopped), ("--no-model", args.no_model), ("--teardown", args.teardown)):
        if on:
            parts.append(flag)
    for name in args.only:
        parts += ["--only", name]
    return " ".join(parts + ["--resume"])


def run_point(args):
    root = pl.project_root()
    pdir, cdir, rdir = point_dir(args, root)
    if args.point in NINE_POINTS:
        # a 09-es fázisok a pont után már nem commitolnak (a merge / a PR megtörtént): a pont
        # mappája elrejti magát a git elől, a fő ágon nem marad commitolatlan fájl
        pdir.mkdir(parents=True, exist_ok=True)
        ignore = pdir / ".gitignore"
        if not ignore.is_file():
            ignore.write_text("*\n", encoding="utf-8")
    state = load_state(pdir)
    if args.resume:
        if not state or not state.get("pending"):
            die(ui("plr_nothing_pending", point=args.point))
    elif state and state.get("done"):
        print(ui("plr_already_done", point=args.point, path=rel(pdir / STATE, root)))
        return report(state, args, root, pdir)
    elif state and state.get("pending"):
        print(ui("plr_still_pending", point=args.point))
        return ask_model(state, args, root, pdir)
    insts = {i.name: i for i in pl.instances(root)}
    # a bekötés hibái: a pontot is érintő hibás példány FAIL_FATAL; a még nem megvalósított pont
    # figyelmeztetés
    for i in insts.values():
        for w in i.warnings:
            print(f"⚠ {i.name}: {w}", file=sys.stderr)
    if not state:
        cycle = cycle_info(root, cdir, rdir, args.point, args.target)
        state = {"point": args.point, "stopped": args.stopped, "no_model": args.no_model,
                 "cycle": cycle, "order": plan(list(insts.values()), args.point, args.teardown, args.only),
                 "results": {}, "pending": None, "done": False}
    cycle = state["cycle"]
    if args.resume:
        p = state["pending"]
        inst = insts.get(p["instance"])
        out_dir = pdir / p["instance"] / ("teardown" if p["kind"] == "teardown" else "")
        data, problem = pl.check_result(out_dir / pl.RESULT_NAME, out_dir)
        if problem:
            data = pl.fatal(ui("plr_invalid_answer", name=p["instance"], why=problem))
        state["results"][key(p)] = entry(p, inst, data, out_dir, root)
        state["pending"] = None
    for step in state["order"]:
        k = key(step)
        if k in state["results"]:
            continue
        inst = insts.get(step["instance"])
        out_dir = pdir / step["instance"] / ("teardown" if step["kind"] == "teardown" else "")
        out_dir.mkdir(parents=True, exist_ok=True)
        if inst is None:
            data = pl.fatal(ui("plr_instance_gone", name=step["instance"]))
        elif inst.errors:
            data = pl.fatal(ui("plr_instance_invalid", name=inst.name, why=inst.errors[0]),
                            instructions=ui("plr_fix_instance", name=inst.name))
        elif inst.code.type == "command":
            data, _ = run_one(inst, step["kind"], out_dir, root, args.point, cycle)
        elif state["no_model"]:
            data = {"contract": pl.CONTRACT, "status": "SKIPPED", "message": "no model in this context",
                    "items": [], "reports": []}
            pl.write_json(out_dir / pl.RESULT_NAME, data)
        else:
            write_input(inst, step["kind"], out_dir, root, args.point, cycle)
            sub = None
            if inst.code.type == "agent":
                sub = subagent(inst)
                if not sub:
                    data = pl.fatal(ui("plr_no_subagent", name=inst.name),
                                    instructions=ui("plr_fix_instance", name=inst.name))
                    state["results"][k] = entry(step, inst, data, out_dir, root)
                    continue
                agent_inputs(out_dir, root, cycle)
            state["pending"] = dict(step, subagent=sub)
            save_state(pdir, state)
            return ask_model(state, args, root, pdir)
        state["results"][k] = entry(step, inst, data, out_dir, root)
        save_state(pdir, state)
    state["done"] = True
    save_state(pdir, state)
    return report(state, args, root, pdir)


def key(step):
    return f"{step['instance']}/{step['kind']}"


def entry(step, inst, data, out_dir, root):
    return {"instance": step["instance"], "kind": step["kind"],
            "code": inst.code.name if inst and inst.code else (inst.code_name if inst else None),
            "type": inst.code.type if inst and inst.code else None,
            "out_dir": rel(out_dir, root), "status": data["status"], "message": data["message"],
            "items": data.get("items") or [], "reports": data.get("reports") or [],
            "instructions": data.get("instructions")}


def ask_model(state, args, root, pdir):
    p = state["pending"]
    inst = pl.load_instance(root / pl.PROJECT_DIR / p["instance"])
    out_dir = pdir / p["instance"] / ("teardown" if p["kind"] == "teardown" else "")
    entry_file = inst.code.entry if inst.code else None
    task = (inst.dir / ((inst.config.get("plugin_settings") or {}).get("instructions") or "instructions.md"))
    print(ui("plr_call_head", name=p["instance"], type=inst.type, kind=p["kind"]))
    print(ui("plr_call_entry", path=rel(entry_file, root) if entry_file else "—"))
    print(ui("plr_call_task", path=rel(task, root)))
    print(ui("plr_call_input", path=rel(out_dir / "input.json", root)))
    print(ui("plr_call_result", path=rel(out_dir / pl.RESULT_NAME, root)))
    if p.get("subagent"):
        print(ui("plr_call_subagent", agent=p["subagent"], inputs=rel(out_dir / "input", root)))
    print(ui("plr_call_then", cmd=resume_cmd(args)))
    return CALL


# ── a következmény ──────────────────────────────────────────────────────────────

def report(state, args, root, pdir):
    point = state["point"]
    results = [state["results"][key(s)] for s in state["order"] if key(s) in state["results"]]
    if not results:
        print(ui("plr_none_bound", point=point))
    warn_only = state.get("stopped") or point in NINE_POINTS
    fatal = fixable = False
    failed_items = []
    for r in results:
        head = f"  {r['instance']} ({r.get('code') or '?'}, {r.get('type') or '?'})" + \
               (" [teardown]" if r["kind"] == "teardown" else "") + f": {r['status']} — {r['message']}"
        print(head)
        for it in r["items"]:
            print(f"    ✗ {it['id']} — {it['text']}")
        for rep in r["reports"]:
            print(ui("plr_report_line", path=f"{r['out_dir']}/{rep}"))
        if r.get("instructions"):
            print(ui("plr_instructions_head"))
            for line in r["instructions"].splitlines():
                print("    | " + line)
        if not r["status"].startswith("FAIL"):
            continue
        if r["kind"] == "teardown" or warn_only:
            print(ui("plr_warn_only", name=r["instance"], status=r["status"]), file=sys.stderr)
            continue
        if r["status"] == "FAIL_FATAL":
            fatal = True
        else:
            fixable = True
            failed_items += [f"{r['instance']}: {it['id']}" for it in r["items"]]
    summary = {"point": point, "results": results}
    pl.write_json(pdir / "plugin-run-summary.json", summary)
    if fatal or (fixable and point != "validate_scan"):
        print(ui("plr_stop", point=point), file=sys.stderr)
        return STOP
    if fixable:
        for item in failed_items:
            print(f"failure-counter --failed-item: \"{item}\"")
        print(ui("plr_fixable", point=point, n=len(failed_items)))
        return FIXABLE
    print(ui("plr_ok", point=point, n=len(results)))
    return CONTINUE


# ── check és preflight ──────────────────────────────────────────────────────────

def check_one(inst, root):
    """(válasz) — egy `command` példány `action: check`-je egy ideiglenes mappában."""
    tmp = Path(tempfile.mkdtemp(prefix="alespec-check-"))
    data, _ = run_one(inst, "check", tmp, root, None, None)
    return data


def cmd_check(name):
    root = pl.project_root()
    d = root / pl.PROJECT_DIR / name
    if not d.is_dir():
        die(ui("pl_no_instance", name=name))
    inst = pl.load_instance(d)
    if inst.errors:
        for e in inst.errors:
            print(f"✗ {e}", file=sys.stderr)
        return STOP
    if inst.code.type != "command":
        print(ui("plr_check_by_model", name=name, type=inst.code.type, path=rel(inst.code.entry, root)))
        return CONTINUE
    data = check_one(inst, root)
    print(f"{name}: {data['status']} — {data['message']}")
    if data.get("instructions"):
        print(ui("plr_instructions_head"))
        for line in data["instructions"].splitlines():
            print("    | " + line)
    return CONTINUE if data["status"] in ("PASS", "SKIPPED") else STOP


def cmd_preflight(points):
    root = pl.project_root()
    insts = pl.instances(root)
    bad = False
    checked = 0
    for i in insts:
        if not i.enabled:
            continue
        here = [p for k in ("run", "teardown") for p in i.points(k)]
        if i.errors:
            if any(p in points or p not in pl.POINT_NAMES for p in here) or not here:
                for e in i.errors:
                    print(f"✗ {i.name}: {e}", file=sys.stderr)
                bad = True
            continue
        if not any(p in points for p in here):
            continue
        if i.code.type != "command":
            print(ui("plr_preflight_skip", name=i.name, type=i.code.type))
            continue
        data = check_one(i, root)
        checked += 1
        print(f"  {i.name} ({i.code.name}): {data['status']} — {data['message']}")
        if data["status"] == "FAIL_FATAL" or data["status"] == "FAIL_FIXABLE":
            if data.get("instructions"):
                for line in data["instructions"].splitlines():
                    print("    | " + line)
            bad = True
    if bad:
        print(ui("plr_preflight_stop"), file=sys.stderr)
        return STOP
    print(ui("plr_preflight_ok", n=checked))
    return CONTINUE


def main(argv=None):
    ap = argparse.ArgumentParser(description=ui("plr_h_desc"))
    ap.add_argument("--point", help=ui("plr_h_point"))
    ap.add_argument("--round-dir", help=ui("plr_h_round_dir"))
    ap.add_argument("--cycle-dir", help=ui("plr_h_cycle_dir"))
    ap.add_argument("--target", help=ui("plr_h_target"))
    ap.add_argument("--resume", action="store_true", help=ui("plr_h_resume"))
    ap.add_argument("--no-model", action="store_true", help=ui("plr_h_no_model"))
    ap.add_argument("--stopped", action="store_true", help=ui("plr_h_stopped"))
    ap.add_argument("--teardown", action="store_true", help=ui("plr_h_teardown"))
    ap.add_argument("--only", action="append", default=[], metavar="INSTANCE", help=ui("plr_h_only"))
    ap.add_argument("--preflight", action="store_true", help=ui("plr_h_preflight"))
    ap.add_argument("--points", help=ui("plr_h_points"))
    ap.add_argument("--check", metavar="INSTANCE", help=ui("plr_h_check"))
    args = ap.parse_args(argv)
    try:
        from secrets_env import load_secrets
        load_secrets(quiet=True)
    except SystemExit:
        raise
    except Exception:  # noqa: BLE001 — a titkok betöltése nélkül is fut (a plugin maga olvas)
        pass
    if args.check:
        return cmd_check(args.check)
    if args.preflight:
        pts = tuple(p.strip() for p in (args.points or ",".join(CI_POINTS)).split(",") if p.strip())
        unknown = [p for p in pts if p not in pl.POINT_NAMES]
        if unknown:
            die(ui("plr_point_not_runnable", point=", ".join(unknown), valid=", ".join(pl.IMPLEMENTED)))
        return cmd_preflight(pts)
    if not args.point:
        ap.print_help(sys.stderr)
        return STOP
    if args.point not in pl.POINT_NAMES:
        die(ui("pl_point_unknown", point=args.point, where="--point", hint="", valid=", ".join(pl.IMPLEMENTED)))
    unknown = [n for n in args.only if not (pl.project_root() / pl.PROJECT_DIR / n).is_dir()]
    if unknown:
        die(ui("pl_no_instance", name=", ".join(unknown)))
    if args.point not in pl.IMPLEMENTED:
        print(ui("pl_point_not_impl", point=args.point, field="--point", where="plugin-run.py"), file=sys.stderr)
        return CONTINUE
    return run_point(args)


if __name__ == "__main__":
    sys.exit(main())
