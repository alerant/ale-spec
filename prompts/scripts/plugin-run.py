#!/usr/bin/env python3
"""The point runner: runs the plugin instances bound to a point, in order, and applies the point's
consequence — from one source, on the developer's machine and in central CI alike.

Any number of instances can run at a point (e.g. `validate_scan`), ordered by their config's `priority`
(lower first, default 10; ties broken by instance name), followed by the point's teardowns
(`teardown`, ordered the same way). The runner writes each instance's input
(`<out_dir>/input.json`) and checks the answer (`<out_dir>/result.json`) against the contract: an
invalid answer is `FAIL_FATAL`. The input also describes the cycle (`cycle`): at the three
validate points the round (`cycle.round`), and if the cycle folder has a `plan.md`, the
`TS-NN` scenarios (`cycle.scenarios`) and the test function → `TC-` / `TS-` pairs
(`cycle.test_cases`); on the stop branch (`--stopped`) the point carries `point.stopped: true`.

**Types.** The runner starts a `command` instance itself (`run.py`, with the instance's `timeout`;
exceeding it is `FAIL_FATAL`). An `mcp` / `agent` instance is called by the model: the runner stops at
the first such instance (`exit 3`), prints what to call (the entry point, the instance's
`instructions.md`, the input, where the answer goes; for `agent`, the subagent's name), and the
model continues with `--resume` after the call — so the `priority` order holds exactly, whatever
the type. The run state lives in the point folder (`plugin-run.json`), so it can be resumed even
after an interrupted session. With `--no-model` (the CI shell step) an `mcp` / `agent` instance is
`SKIPPED` ("no model in this context"); in CI (`alespec_plugin.in_ci()`) an `mcp` / `agent` instance
with `plugin_settings.skip_in_ci: true` is `SKIPPED` without calling the model.

**The answer's `warnings` field** (optional, allowed with any status): each text becomes a
`⚠ <instance>: <text>` line in the output and is also written to `plugin-run-summary.json` — the phase
carries it into its closing message.

**The point folder** (`out_dir` is a fixed property of the point, relative to the project root):

  points with `--round-dir`         <round-dir>/plugins/<point>/<instance>/
    before_validate / validate_scan / after_validate   (the validation round: …/validate/round-NN)
    analyze_scan                                       (the analyze iteration: <cycle>/analyze/iter-NN)
    implement_check                                    (<cycle>/test-report/implement; the fixer's
                                                        self-check: <round>/self-check;
                                                        small-change: test-runs/small-change/<UTC>)
  other points of phases 01–08      <cycle>/plugins/<point>/<instance>/
  project_setup_sources             specs/project-setup/plugins/<point>/<instance>/ (no cycle,
                                    no `--cycle-dir` needed: the second run of `/as-project-setup`)
  brainstorm_sources                .as-brainstorm/plugins/<point>/run-NN/<instance>/ (no cycle, git-ignored
                                    with the brainstorm's working files; every call a new `run-NN/`)
  the 09 points                     <cycle>/test-report/<phase>/plugins/<point>/<instance>/
                                    (<phase>: merge-deploy-test · create-pr · merge)

At the attempt-based points (`implement_check`, `before_deploy`, `after_deploy`, the three review points
and the six source points)
an `attempt-NN/` subfolder sits before `<instance>/`: the first run is `attempt-01/`, `--attempt <n>`
is `attempt-<n>/`. At the review points (`spec_review`, `plan_code_review`, `plan_test_review`)
there is also a `run-NN/` before that: every new call (without flags) opens the next free `run-NN/`
— each quality check of the phase is a new run —, while `--attempt n` and `--resume` run in
the latest one. At the source points (`project_setup_sources`, `cycle_open_sources`, `spec_sources`,
`plan_code_sources`, `plan_test_sources`, `implement_sources`) a call without flags gets the latest
attempt (re-entry gets the recorded result); after an attempt closed as stopped with `--mark-stopped`
it opens the next one. Teardown writes into the `teardown/` subfolder of the instance folder. The
folder of the 09 points hides itself from git (`.gitignore` = `*`): the phase no longer commits after
the point.

**The question point** (`brainstorm_sources`, `/as-brainstorm`): every call carries a question
(`--query "<text>"`, required), written into the input as `point.query`; the bound instances answer it from
their own source (Confluence pages, Jira issues, the company knowledge base) with Markdown reports. A
`FAIL_*` there is only a warning (exit 0): the brainstorm goes on without that source.

**The consequence** (decided by the point, not the plugin):

  validate_scan, analyze_scan        FAIL_FIXABLE → exit 1 (the fix loop; `validate_scan` items
                                     as `failure-counter --failed-item: "<instance>: <id>"`
                                     lines, other points' as `fixable-item: "<instance>: <id>"`)
  validate_scan FAIL_FATAL from an   exit 2 with `fatal-ask: "<instance>"` lines: the phase asks —
  `on_fatal: ask` instance           retry (`--only <instance>`, the other results stay) ·
                                     continue without it (`--accept-skip <instance> --reason "<why>"`:
                                     the instance is `SKIPPED`, with a `user_decision` field and a `⚠` line) · stop
  spec_review, plan_code_review,     FAIL_FIXABLE → exit 1 (the phase fixes and reruns with `--attempt n --only
  plan_test_review, implement_check  <instance>`); a review point's FAIL_FIXABLE is exit 2
                                     when the phase's external review has been accepted
  the source points (project_setup_, FAIL_FIXABLE and FAIL_FATAL → exit 1 (the phase asks:
  cycle_open_, spec_, plan_code_,    retry with `--attempt n --only <instance>`, at most 3
  plan_test_, implement_sources)     attempts · continue without the source · stop with `--mark-stopped`)
  implement_check FAIL_FATAL         warning line, exit 0 (the check did not run, the phase
                                     can be closed); with `--strict` (small-change) exit 2
  the 09 `after_merge_deploy_test`, `after_create_pr`, `after_merge`, and `brainstorm_sources`
                                     FAIL_* → warning line, exit 0
  every other point                  FAIL_* → exit 2 (stop, a human decides)
  `--stopped` (the phase's stop branch) and teardown: FAIL_* → warning line, exit 0

A point runs once per folder: calling a finished point again returns the recorded result (per
attempt at the attempt-based points; at the review points every new call is a new `run-NN/`). The
exceptions are a point closed with a stop (exit 2): calling it again — after the required action is
done — reruns it; and a point run on the stop branch (`--stopped`): a call without `--stopped` (the
real close) reruns it.

Usage:

  plugin-run.py --point <point> (--round-dir <round> | --cycle-dir <cycle>) [--stopped] [--no-model]
  plugin-run.py --point project_setup_sources   # no cycle: the sources of `/as-project-setup`
  plugin-run.py --point brainstorm_sources --query "<question>"   # no cycle: a question of `/as-brainstorm`
  plugin-run.py --point <point> … --resume      # after the model call: check the answer, continue
  plugin-run.py --point <point> … --teardown    # only the point's teardowns
  plugin-run.py --point <point> … --attempt <n> --only <instance>   # rerun: only the failed instance
  plugin-run.py --point implement_check … --strict                  # FAIL_FATAL also stops
  plugin-run.py --point <source-point> --cycle-dir <cycle> --mark-stopped   # stop the source point
  plugin-run.py --point validate_scan --round-dir <round> --accept-skip <instance> --reason "<why>"
                                                # `on_fatal: ask`: continue without the instance
  plugin-run.py --preflight [--points <p1,p2>]  # `check` of the enabled `command` instances
  plugin-run.py --check <instance>              # `check` of one instance (for `/as-project-setup`)

Exit code: 0 = continue · 1 = fixable items (the phase or the loop fixes them) · 2 = stop
(a human decides; the error is named) · 3 = the model must call an `mcp` / `agent` instance,
then `--resume`.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import shutil
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
from lang_keys import fld, ui  # noqa: E402
import plugin_loader as pl  # noqa: E402
from alespec_plugin import in_ci  # noqa: E402

HERE = Path(__file__).resolve().parent
STATE = "plugin-run.json"
VALIDATE_POINTS = ("before_validate", "validate_scan", "after_validate")
# points with `--round-dir`: their folder is `<round-dir>/plugins/<point>/`
ROUND_POINTS = VALIDATE_POINTS + ("analyze_scan", "implement_check")
# the 09 points: `<cycle>/test-report/<phase>/plugins/<point>/`, hidden from git
PHASE_DIRS = {"before_merge_deploy_test": "merge-deploy-test", "before_deploy": "merge-deploy-test",
              "after_deploy": "merge-deploy-test", "after_merge_deploy_test": "merge-deploy-test",
              "before_create_pr": "create-pr", "after_create_pr": "create-pr",
              "before_merge": "merge", "after_merge": "merge"}
NINE_POINTS = tuple(PHASE_DIRS)
# the review points and their phase (for the external review's summary file)
REVIEW_POINTS = {"spec_review": "02", "plan_code_review": "03b", "plan_test_review": "03b"}   # the plan: reviewed whole
# the source points (before the proposals of the second `00` run, the `01` roadmap block, the `02` / `03a` /
# `03b` draft and the first `06` task): their output is the source of the document (the proposal table, the
# roadmap block, the `implement-log`); both FAIL_FIXABLE and FAIL_FATAL are exit 1 — the phase asks (retry /
# continue without the source / stop with `--mark-stopped`)
SOURCE_POINTS = ("project_setup_sources", "cycle_open_sources", "spec_sources", "plan_code_sources",
                 "plan_test_sources", "implement_sources")
# points without a cycle: their folder is `specs/project-setup/plugins/<point>/` (the `00` trail, committed)
SETUP_POINTS = ("project_setup_sources",)
SETUP_DIR = Path("specs") / "project-setup"
# the question points: no cycle, every call a new `run-NN/` with its question (`--query`), the folder in the
# brainstorm's git-ignored working folder; a `FAIL_*` only warns
QUERY_POINTS = ("brainstorm_sources",)
QUERY_DIR = Path(".as-brainstorm") / "plugins"
SOURCE_RETRY_LIMIT = 3
# repeatable points: every call is a new run (`run-NN/`) — `/as-manual-test-plan` syncs again after every
# write of the plan (Planned, then Implemented mode)
RERUN_POINTS = ("after_manual_test_plan",)
# attempt-based points: an `attempt-NN/` subfolder (the first run too)
ATTEMPT_POINTS = tuple(REVIEW_POINTS) + ("implement_check", "before_deploy", "after_deploy") + SOURCE_POINTS \
    + RERUN_POINTS
# fixable points: FAIL_FIXABLE → exit 1; `--only` exists only here
FIXABLE_POINTS = ("validate_scan", "analyze_scan") + tuple(REVIEW_POINTS) + ("implement_check",) + SOURCE_POINTS
# the 09 `after` points: FAIL_* → warning
WARN_POINTS = ("after_merge_deploy_test", "after_create_pr", "after_merge") + RERUN_POINTS + QUERY_POINTS
# the points of the PR round in central CI (the basis of `ci-run-review-merge.sh --preflight`)
CI_POINTS = ("before_validate", "validate_scan", "after_validate", "implement_check", "before_merge",
             "after_merge")
SUBAGENTS = ("low", "medium", "high")
MODEL_TYPES = ("mcp", "agent")
# The training quick flow (`--training-mode`, a cycle with `spec-plan.md` and no `plan.md`) runs only the
# `command` instances of these points: a model-run instance (`mcp` / `agent`) costs minutes per call.
TRAINING_QF_FAST_POINTS = ("implement_check", "validate_scan")


def training_quick_flow(cdir):
    """True in a training installation for a quick-flow cycle folder."""
    try:
        import training_banner
    except ImportError:
        return False
    return (cdir is not None and training_banner.training_mode(HERE) and (Path(cdir) / "spec-plan.md").is_file()
            and not (Path(cdir) / "plan.md").is_file())
CONTINUE, FIXABLE, STOP, CALL = 0, 1, 2, 3


# ── the environment ─────────────────────────────────────────────────────────────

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
    if point in VALIDATE_POINTS and round_dir:
        m = re.search(r"round-0*(\d+)", Path(round_dir).name)
        info["round"] = {"number": int(m.group(1)) if m else None,
                         "dir": Path(os.path.relpath(Path(round_dir).resolve(), root)).as_posix()}
    info.update(plan_data(cycle_dir))
    info.update(inventory_data(root))
    if point in RERUN_POINTS:
        info.update(manual_data(cycle_dir))
    return info


def manual_data(cycle_dir):
    """Machine data from the cycle's `manual-test-plan.md` for the input (`manual`: the mode, the
    environment start commands and the `TG-NN` groups with their steps); empty without the file."""
    f = Path(cycle_dir) / "manual-test-plan.md" if cycle_dir else None
    if not f or not f.is_file():
        return {}
    try:
        import doc_parsers as dp
        return {"manual": dp.manual_test_groups(f.read_text(encoding="utf-8"))}
    except Exception as e:  # noqa: BLE001 — reading the plan must not stop the point
        print(f"⚠ manual-test-plan.md: {e}", file=sys.stderr)
        return {}


def plan_data(cycle_dir):
    """Machine data from the cycle's `plan.md` for the input: `scenarios` (the `TS-NN`
    scenarios split into fields and steps) and `test_cases` (test function →
    `TC-` / `TS-` IDs); empty without `plan.md` (or if it is unreadable)."""
    plan_file = Path(cycle_dir) / "plan.md" if cycle_dir else None
    if not plan_file or not plan_file.is_file():
        return {}
    try:
        import doc_parsers as dp
        text = plan_file.read_text(encoding="utf-8")
        return {"scenarios": dp.ts_scenarios(text), "test_cases": dp.plan_test_case_map(text),
                "tc_ts": dp.plan_tc_ts_map(text), "ti_refs": dp.plan_ti_refs(text)}
    except Exception as e:  # noqa: BLE001 — reading the plan must not stop the point
        print(f"⚠ plan.md: {e}", file=sys.stderr)
        return {}


INVENTORY_FIELDS = (("environment", "f_environment"), ("goal", "f_goal"), ("expected", "f_expected_result"),
                    ("run_command", "f_run_command"), ("recipe", "f_recipe"), ("last_run", "f_last_run"),
                    ("source_cycle", "f_source_cycle"), ("source_group", "f_source_group"))


def inventory_data(root):
    """The project's test inventory (`docs-generated/test-inventory/`) for the input (`inventory`: the
    `TI-…` items with fields, steps (with the per-step expected result and the tests of each step), the files of
    the run command and test-name selectors) — project-level
    test cases, independent of any cycle; empty without the folder."""
    try:
        import doc_parsers as dp
        items = dp.read_inventory(root)
        if items is None:
            return {}
        out = []
        for it in items:
            row = {"id": it["id"], "title": it.get("title") or "", "category": it.get("category") or "",
                   "retired": bool(it.get("retired")),
                   "steps": [re.sub(r"^\d+\.\s*", "", x) for x in it.get("steps") or []],
                   "step_expected": [d.get("expected") or "" for d in it.get("step_details") or []],
                   "step_tests": [list(d.get("tests") or []) for d in it.get("step_details") or []],
                   "files": sorted(dp.item_paths(it, Path(root))[0]), "selectors": dp.inventory_selectors(it)}
            for key, field in INVENTORY_FIELDS:
                row[key] = (it["fields"].get(fld(field)) or "").strip()
            out.append(row)
        return {"inventory": out}
    except Exception as e:  # noqa: BLE001 — reading the inventory must not stop the point
        print(f"⚠ {INVENTORY_PATH_HINT}: {e}", file=sys.stderr)
        return {}


INVENTORY_PATH_HINT = "docs-generated/test-inventory/"


def resolve(path, root):
    path = Path(path)
    return path if path.is_absolute() else root / path


def find_cycle(start, root):
    """The nearest ancestor of `--round-dir` named `cycle-NN…` inside the project; None if there is
    none (a `small-change` round)."""
    root = Path(root).resolve()
    for d in [start, *start.parents]:
        if d.resolve() == root:
            return None
        if pl.cycle_token(d.name):
            return d
    return None


def review_run(base, args):
    """The review point's run folder (`run-NN`): a new call → the next free one, unless a call is
    still pending in the latest; `--resume` and `--attempt n` (n > 1) → the latest."""
    runs = []
    if base.is_dir():
        for d in base.iterdir():
            m = re.fullmatch(r"run-(\d+)", d.name)
            if m and d.is_dir():
                runs.append(int(m.group(1)))
    last = max(runs) if runs else None
    if args.resume or (args.attempt or 1) > 1:
        return f"run-{(last or 1):02d}"
    if last:
        latest = base / f"run-{last:02d}"
        for st in sorted(latest.glob("attempt-*/" + STATE)) + sorted(latest.glob(STATE)):
            s = load_state(st.parent)
            if s and not s.get("done"):
                return f"run-{last:02d}"
    return f"run-{(last or 0) + 1:02d}"


def point_dir(args, root):
    """The point folder (absolute), the cycle folder (or None) and the round folder (or None);
    `SystemExit(2)` on error."""
    point = args.point
    rd = None
    if point in SETUP_POINTS:
        cycle = None
        base = root / SETUP_DIR / "plugins" / point
    elif point in QUERY_POINTS:
        cycle = None
        base = root / QUERY_DIR / point
    elif point in ROUND_POINTS:
        if not args.round_dir:
            die(ui("plr_need_round_dir", point=point))
        rd = resolve(args.round_dir, root)
        if args.cycle_dir:
            cycle = resolve(args.cycle_dir, root)
        elif point in VALIDATE_POINTS:
            cycle = rd.parent.parent.parent
        else:
            cycle = find_cycle(rd, root)
        base = rd / "plugins" / point
    else:
        if not args.cycle_dir:
            die(ui("plr_need_cycle_dir", point=point))
        cycle = resolve(args.cycle_dir, root)
        if point in NINE_POINTS:
            base = cycle / "test-report" / PHASE_DIRS[point] / "plugins" / point
        else:
            base = cycle / "plugins" / point
    if point in REVIEW_POINTS or point in RERUN_POINTS or point in QUERY_POINTS:
        base = base / review_run(base, args)
    if point in SOURCE_POINTS and args.attempt is None:
        base = base / f"attempt-{source_attempt(base, args):02d}"
    elif point in ATTEMPT_POINTS:
        base = base / f"attempt-{(args.attempt or 1):02d}"
    return base, cycle, rd


def attempt_numbers(base):
    """The numbers of the `attempt-NN/` attempts in the point folder, in ascending order."""
    nums = []
    if base.is_dir():
        for d in base.iterdir():
            m = re.fullmatch(r"attempt-(\d+)", d.name)
            if m and d.is_dir():
                nums.append(int(m.group(1)))
    return sorted(nums)


def source_attempt(base, args):
    """The source point's attempt when called without flags: the latest (re-entry gets the recorded
    result); if the latest closed with a stop (`--mark-stopped`), the next one — when the phase is
    restarted, the point runs again in a new attempt."""
    nums = attempt_numbers(base)
    if not nums:
        return 1
    last = nums[-1]
    state = load_state(base / f"attempt-{last:02d}")
    if state and state.get("done") and state.get("exit") == STOP and not args.resume and not args.mark_stopped:
        return last + 1
    return last


def source_retry_line(pdir, point, failed):
    """After a source point fails: which attempt this is since the last stop, and the exact command
    for the next step (or that the limit has been reached)."""
    base = pdir.parent
    nums = attempt_numbers(base)
    since = 0
    for n in reversed(nums):
        st = load_state(base / f"attempt-{n:02d}")
        if st and st.get("marked_stopped"):
            break
        since += 1
    current = int(pdir.name.split("-")[1])
    if since >= SOURCE_RETRY_LIMIT:
        return ui("plr_source_retry_limit", n=since, limit=SOURCE_RETRY_LIMIT)
    only = " ".join(f"--only {name}" for name in failed)
    line = ui("plr_source_retry", n=since, limit=SOURCE_RETRY_LIMIT, point=point, next=current + 1, only=only)
    # the command of a point without a cycle has no `--cycle-dir`
    return re.sub(r" --cycle-dir <[^>]+>", "", line) if point in SETUP_POINTS else line


def mark_stopped(args):
    """`--mark-stopped`: the source point's latest attempt closes with a stop (`exit 2`) — after the
    phase's stop branch (`after_*` `--stopped`), restarting the phase runs the point in a new attempt."""
    root = pl.project_root()
    pdir, _cdir, _rdir = point_dir(args, root)
    state = load_state(pdir)
    if not state or not state.get("done"):
        die(ui("plr_mark_stopped_nothing", point=args.point))
    state["exit"] = STOP
    state["marked_stopped"] = True
    save_state(pdir, state)
    print(ui("plr_mark_stopped_ok", point=args.point, path=rel(pdir, root)))
    return CONTINUE


def accept_skip(args):
    """`--accept-skip <instance> --reason "<why>"`: after a `FAIL_FATAL` from an `on_fatal: ask`
    instance the User chose to continue — the instance result becomes `SKIPPED` with a `user_decision`
    field (the original status, message and the reason), and the point's consequence is recomputed."""
    if args.point not in pl.ON_FATAL_POINTS:
        die(ui("plr_accept_skip_not_here", point=args.point, valid=", ".join(pl.ON_FATAL_POINTS)))
    reason = (args.reason or "").strip()
    if not reason:
        die(ui("plr_accept_skip_reason"))
    root = pl.project_root()
    pdir, cdir, _rdir = point_dir(args, root)
    state = load_state(pdir)
    name = args.accept_skip
    k = f"{name}/run"
    r = (state or {}).get("results", {}).get(k) if state and state.get("done") else None
    if not r or r.get("status") != "FAIL_FATAL" or r.get("on_fatal") != "ask":
        die(ui("plr_accept_skip_nothing", name=name, point=args.point))
    r["user_decision"] = {"decision": "skip", "reason": reason, "status": r["status"], "message": r["message"]}
    r.update(status="SKIPPED", message=ui("plr_user_skip_msg", reason=reason), items=[])
    state["results"][k] = r
    code = report(state, args, root, pdir, cdir)
    state["exit"] = code
    save_state(pdir, state)
    return code


def die(msg, code=STOP):
    print(msg, file=sys.stderr)
    raise SystemExit(code)


def rel(path, root):
    try:
        return Path(path).resolve().relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        return Path(os.path.relpath(Path(path).resolve(), Path(root).resolve())).as_posix()


# ── one instance: input and run ──────────────────────────────────────────────────

def write_input(inst, action, out_dir, root, point=None, cycle=None, stopped=False, query=None):
    out_dir.mkdir(parents=True, exist_ok=True)
    stale = out_dir / pl.RESULT_NAME
    if stale.exists():
        stale.unlink()
    data = {"contract": pl.CONTRACT,
            "plugin": {"name": inst.name, "code": inst.code.name, "type": inst.code.type,
                       "version": inst.code.version},
            "action": action, "project_root": Path(root).resolve().as_posix(),
            "out_dir": rel(out_dir, root), "code_dir": inst.code.dir.resolve().as_posix(),
            "instance_dir": rel(inst.dir, root)}
    if point:
        data["point"] = {"phase": pl.PHASE_OF.get(point), "name": point}
        if stopped:
            data["point"]["stopped"] = True
        if query:
            data["point"]["query"] = query
    if cycle:
        data["cycle"] = cycle
    path = out_dir / "input.json"
    pl.write_json(path, data)
    return path


def agent_inputs(out_dir, root, cycle):
    """The pre-written inputs of an `agent` instance: the cycle's diff and the changed files."""
    d = out_dir / "input"
    d.mkdir(parents=True, exist_ok=True)
    base, head = (cycle or {}).get("base_commit"), (cycle or {}).get("head_commit")
    diff = names = ""
    if base and head:
        diff = git(root, "diff", f"{base}..{head}") or ""
        names = git(root, "diff", "--name-only", f"{base}..{head}") or ""
    (d / "diff.patch").write_text(diff + ("\n" if diff else ""), encoding="utf-8")
    (d / "changed-files.txt").write_text(names + ("\n" if names else ""), encoding="utf-8")


def run_one(inst, action, out_dir, root, point, cycle, stopped=False, query=None):
    """One `command` instance: (answer, output)."""
    inp = write_input(inst, action, out_dir, root, point, cycle, stopped, query)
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
    """The subagent of an `agent` instance (`as-plugin-agent-<level>`); None if the level is missing."""
    level = ((inst.config.get("plugin_settings") or {}).get("subagent") or "").strip().lower()
    return f"as-plugin-agent-{level}" if level in SUBAGENTS else None


# ── running the point ──────────────────────────────────────────────────────────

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
    if not only:
        out += [{"instance": i.name, "kind": "teardown"} for i in pl.bound(insts, point, "teardown")]
    return out


def resume_cmd(args):
    parts = [f"python3 {Path(__file__).resolve().parent.as_posix()}/plugin-run.py", "--point", args.point]
    for flag, val in (("--round-dir", args.round_dir), ("--cycle-dir", args.cycle_dir), ("--target", args.target)):
        if val:
            parts += [flag, val]
    if args.attempt:
        parts += ["--attempt", str(args.attempt)]
    for flag, on in (("--stopped", args.stopped), ("--no-model", args.no_model), ("--teardown", args.teardown),
                     ("--strict", args.strict)):
        if on:
            parts.append(flag)
    for name in args.only:
        parts += ["--only", name]
    return " ".join(parts + ["--resume"])


def catch_up(args):
    """`--only` is also valid at a non-fixable point if the point has already run and the names include
    an instance bound later (the catch-up command from `--check`), or one whose recorded result is
    not `PASS` (a retry after an error — e.g. the "publish again" command of `confluence-docbridge`)."""
    if args.resume or args.teardown:
        return False
    try:
        root = pl.project_root()
        state = load_state(point_dir(args, root)[0])
    except SystemExit:
        return False
    if not (state and state.get("done")):
        return False
    ran = {st["instance"] for st in state.get("order") or []}
    return bool(set(args.only) - ran or set(args.only) & retry_names(state))


def retry_names(state):
    """The instances of a finished point whose recorded result is not `PASS` (these can be retried)."""
    return {r["instance"] for r in (state.get("results") or {}).values() if r.get("status") != "PASS"}


def run_point(args):
    root = pl.project_root()
    pdir, cdir, rdir = point_dir(args, root)
    if args.point in NINE_POINTS:
        # the 09 phases no longer commit after the point (the merge / the PR has happened): the point
        # folder hides itself from git, so no uncommitted file is left on the main branch
        pdir.mkdir(parents=True, exist_ok=True)
        ignore = cdir / "test-report" / PHASE_DIRS[args.point] / "plugins" / ".gitignore"
        if not ignore.is_file():
            ignore.write_text("*\n", encoding="utf-8")
    state = load_state(pdir)
    if args.resume:
        if not state or not state.get("pending"):
            die(ui("plr_nothing_pending", point=args.point))
    elif state and state.get("done") and not args.stopped and (state.get("exit") == STOP or state.get("stopped")):
        # a point closed with a stop is rerun when called again (after the required action), and a point
        # run on the stop branch (`--stopped`) is rerun at the real close; with `--only` (the `on_fatal: ask`
        # retry) only the named instances rerun, the other results stay
        print(ui("plr_rerun_after_stop", point=args.point))
        if args.only and not state.get("stopped"):
            state = dict(state, results={k: v for k, v in state["results"].items()
                                         if v["instance"] not in args.only},
                         done=False, pending=None, exit=None)
        else:
            state = None
    elif state and state.get("done") and (set(args.only) - {st["instance"] for st in state.get("order") or []}
                                          or set(args.only) & retry_names(state)):
        # catching up an instance bound later at a point that has already run: earlier results stay,
        # only the new `--only` instances run (below, by extending the order)
        print(ui("plr_catch_up", point=args.point, names=", ".join(args.only)))
    elif state and state.get("done"):
        print(ui("plr_already_done", point=args.point, path=rel(pdir / STATE, root)))
        return report(state, args, root, pdir, cdir)
    elif state and state.get("pending"):
        print(ui("plr_still_pending", point=args.point))
        return ask_model(state, args, root, pdir)
    insts = {i.name: i for i in pl.instances(root)}
    # binding errors: a broken instance that affects this point is FAIL_FATAL, the rest are warnings
    for i in insts.values():
        for w in i.warnings:
            print(f"⚠ {i.name}: {w}", file=sys.stderr)
    if state and state.get("done") and args.only:
        # a named instance whose result is not `PASS` runs again: its old result is dropped
        again = set(args.only) & retry_names(state)
        if again:
            state = dict(state, results={k: r for k, r in state["results"].items() if r["instance"] not in again})
        more = [st for st in plan(list(insts.values()), args.point, args.teardown, args.only)
                if key(st) not in state["results"] and key(st) not in {key(o) for o in state["order"]}]
        state = dict(state, order=list(state["order"]) + more, done=False, pending=None)
    if not state:
        # the input of a point without a cycle has no `cycle` (the sources of `/as-project-setup`)
        cycle = None if args.point in SETUP_POINTS + QUERY_POINTS \
            else cycle_info(root, cdir, rdir, args.point, args.target)
        state = {"point": args.point, "query": args.query, "stopped": args.stopped, "no_model": args.no_model,
                 "strict": args.strict, "attempt": int(pdir.name.split("-")[1]) if args.point in ATTEMPT_POINTS else None,
                 "cycle": cycle, "order": plan(list(insts.values()), args.point, args.teardown, args.only),
                 "results": {}, "pending": None, "done": False}
    cycle = state["cycle"]
    if args.resume:
        p = state["pending"]
        inst = insts.get(p["instance"])
        out_dir = pdir / p["instance"] / ("teardown" if p["kind"] == "teardown" else "")
        data, problem = pl.check_result(out_dir / pl.RESULT_NAME, out_dir)
        # an `mcp` answer built on tool calls (PASS / FAIL_FIXABLE) also saves the raw replies:
        # without them the summary cannot be verified
        if (not problem and inst is not None and inst.code.type == "mcp"
                and data.get("status") in ("PASS", "FAIL_FIXABLE") and not any(out_dir.glob("mcp-reply-*"))):
            problem = ui("plr_mcp_no_reply")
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
            data, _ = run_one(inst, step["kind"], out_dir, root, args.point, cycle, state.get("stopped"),
                              state.get("query"))
        elif state["no_model"]:
            data = {"contract": pl.CONTRACT, "status": "SKIPPED", "message": "no model in this context",
                    "items": [], "reports": []}
            pl.write_json(out_dir / pl.RESULT_NAME, data)
        elif inst.code.type in MODEL_TYPES and args.point in TRAINING_QF_FAST_POINTS and training_quick_flow(cdir):
            data = {"contract": pl.CONTRACT, "status": "SKIPPED", "message": ui("plr_training_qf_skip"),
                    "items": [], "reports": []}
            pl.write_json(out_dir / pl.RESULT_NAME, data)
        elif inst.code.type in MODEL_TYPES and (inst.config.get("plugin_settings") or {}).get("skip_in_ci") is True \
                and in_ci():
            # a model-run instance cannot be called in CI (nobody to ask, no personal sign-in):
            # with `skip_in_ci: true` it is SKIPPED without calling the model
            data = {"contract": pl.CONTRACT, "status": "SKIPPED",
                    "message": "skip_in_ci: CI run — the model instance was not called",
                    "items": [], "reports": []}
            pl.write_json(out_dir / pl.RESULT_NAME, data)
        else:
            write_input(inst, step["kind"], out_dir, root, args.point, cycle, state.get("stopped"), state.get("query"))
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
    code = report(state, args, root, pdir, cdir)
    state["exit"] = code
    save_state(pdir, state)
    return code


def key(step):
    return f"{step['instance']}/{step['kind']}"


def entry(step, inst, data, out_dir, root):
    return {"instance": step["instance"], "kind": step["kind"],
            "code": inst.code.name if inst and inst.code else (inst.code_name if inst else None),
            "type": inst.code.type if inst and inst.code else None,
            "out_dir": rel(out_dir, root), "status": data["status"], "message": data["message"],
            "items": data.get("items") or [], "reports": data.get("reports") or [],
            "instructions": data.get("instructions"), "warnings": data.get("warnings") or [],
            "on_fatal": inst.on_fatal if inst else "stop"}


def ask_model(state, args, root, pdir):
    p = state["pending"]
    inst = pl.load_instance(pl.instances_dir(root) / p["instance"])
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


# ── the consequence ────────────────────────────────────────────────────────────

def review_accepted(cdir, point, root):
    """Has the external review of the review point's phase been accepted (the latest summary file says
    `Elfogadva`)? Without calling the provider, from the summary files (the reader of `external-review-check.py`)."""
    if point not in REVIEW_POINTS or cdir is None:
        return False
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "external_review_check", Path(__file__).resolve().with_name("external-review-check.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _, latest = mod.phase_review(Path(cdir), REVIEW_POINTS[point], root=Path(root))
    except Exception:  # noqa: BLE001 — unreadable summary: no accepted review
        return False
    return bool(latest) and latest["status"] in ("er_accepted", "er_accepted_override")


def report(state, args, root, pdir, cdir=None):
    point = state["point"]
    results = [state["results"][key(s)] for s in state["order"] if key(s) in state["results"]]
    if not results:
        print(ui("plr_none_bound", point=point))
    warn_only = state.get("stopped") or point in WARN_POINTS
    fatal = fixable = False
    failed_items, ask_items = [], []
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
        for w in r.get("warnings") or []:
            print(f"⚠ {r['instance']}: {w}")
        if r.get("user_decision"):
            print(ui("plr_user_skip_warn", name=r["instance"], reason=r["user_decision"]["reason"]))
        if not r["status"].startswith("FAIL"):
            continue
        if r["kind"] == "teardown" or warn_only:
            print(ui("plr_warn_only", name=r["instance"], status=r["status"]), file=sys.stderr)
            continue
        if point in SOURCE_POINTS:
            # a source point failed (FAIL_FIXABLE or FAIL_FATAL): the phase asks
            fixable = True
            failed_items.append(r["instance"])
            continue
        if r["status"] == "FAIL_FATAL":
            if point in pl.ON_FATAL_POINTS and r.get("on_fatal") == "ask":
                # `on_fatal: ask`: not a stop — the phase asks the User
                ask_items.append(r["instance"])
                continue
            if point == "implement_check" and not state.get("strict"):
                # the check never started: the phase can be closed, the closing message warns
                print(ui("plr_warn_fatal_check", name=r["instance"]), file=sys.stderr)
                continue
            fatal = True
        else:
            fixable = True
            failed_items += [f"{r['instance']}: {it['id']}" for it in r["items"]]
    summary = {"point": point, "attempt": state.get("attempt"), "results": results}
    pl.write_json(pdir / "plugin-run-summary.json", summary)
    accepted = fixable and not fatal and review_accepted(cdir, point, root)
    if accepted:
        print(ui("plr_review_accepted", point=point), file=sys.stderr)
    if fatal or accepted or (fixable and point not in FIXABLE_POINTS):
        print(ui("plr_stop", point=point), file=sys.stderr)
        return STOP
    if ask_items:
        cmd = resume_cmd(args).rsplit(" --resume", 1)[0]
        cmd = " ".join(w for w in cmd.split(" ") if w != "--only" and w not in args.only)
        for name in ask_items:
            print(f"fatal-ask: \"{name}\"")
        print(ui("plr_fatal_ask", point=point, n=len(ask_items),
                 retry=cmd + "".join(f" --only {n}" for n in ask_items),
                 skip=cmd + f" --accept-skip {ask_items[0]} --reason \"<…>\""))
        return STOP
    if fixable and point in SOURCE_POINTS:
        for name in failed_items:
            print(f"source-failed: \"{name}\"")
        print(ui("plr_source_failed", point=point, n=len(failed_items)))
        print(source_retry_line(pdir, point, failed_items))
        return FIXABLE
    if fixable:
        prefix = "failure-counter --failed-item" if point == "validate_scan" else "fixable-item"
        for item in failed_items:
            print(f"{prefix}: \"{item}\"")
        print(ui("plr_fixable", point=point, n=len(failed_items)))
        return FIXABLE
    print(ui("plr_ok", point=point, n=len(results)))
    return CONTINUE


# ── check and preflight ─────────────────────────────────────────────────────

def check_one(inst, root):
    """(answer) — the `action: check` of one `command` instance in a temporary folder."""
    tmp = Path(tempfile.mkdtemp(prefix="alespec-check-"))
    try:
        data, _ = run_one(inst, "check", tmp, root, None, None)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)     # the check's answer is read; the folder would pile up in /tmp
    return data


SECRET_FILE = "local.env"


def ensure_secret_placeholders(root, inst):
    """The instance's secret names (the `*_env` keys of `plugin_settings`): if a name is neither in the
    environment nor in a file under `.alespec-secrets/` / `.alespec-env/`, an empty line (`NAME=`) is
    appended to `.alespec-secrets/local.env` (the file is created if missing) — the developer only fills
    in the value. Never writes or prints a value. → [the names added]."""
    from secrets_env import ENV_DIR, SECRETS_DIR, read_folder
    names = []
    for key, value in sorted((inst.config.get("plugin_settings") or {}).items()):
        if key.endswith("_env") and isinstance(value, str) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", value):
            names.append(value)
    if not names:
        return []
    known = {n for folder in (SECRETS_DIR, ENV_DIR) for n, _ in read_folder(Path(root) / folder)}
    missing = [n for n in dict.fromkeys(names) if n not in known and n not in os.environ]
    if not missing:
        return []
    target = Path(root) / SECRETS_DIR / SECRET_FILE
    target.parent.mkdir(parents=True, exist_ok=True)
    head = "" if target.is_file() else ui("plr_secret_file_head") + "\n"
    try:
        old = target.read_text(encoding="utf-8") if target.is_file() else ""
    except OSError:
        old = ""
    sep = "" if (not old or old.endswith("\n")) else "\n"
    with open(target, "a", encoding="utf-8") as fh:
        fh.write(head + sep + "".join(f"{n}=\n" for n in missing))
    return missing


def missed_points(root, inst):
    """The running cycle (the current branch's cycle) is already past one of the instance's cycle-level
    points: the point has run (`specs/<cycle>/plugins/<point>/plugin-run.json`) and the instance was not
    in it — an instance bound later. [(point, cycle folder)]; round-level points (validation) repeat,
    so there is nothing to report for them."""
    branch = git(root, "rev-parse", "--abbrev-ref", "HEAD") or ""
    specs = Path(root) / "specs"
    hits = [d.name for d in specs.iterdir() if d.is_dir() and d.name.startswith("cycle-")
            and d.name in branch] if specs.is_dir() and branch else []
    if not hits:
        return []
    cycle = f"specs/{max(hits, key=len)}"
    out = []
    for point in inst.points("run"):
        rec = Path(root) / cycle / "plugins" / point / "plugin-run.json"
        if not rec.is_file():
            continue
        try:
            ran = json.loads(rec.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if inst.name not in {st.get("instance") for st in ran.get("order") or []}:
            out.append((point, cycle))
    return out


def _mark(status):
    """The status mark at the start of the line: green ✓ (PASS), red ✗ (FAIL_*), yellow – (SKIPPED);
    colored only on a terminal and when `NO_COLOR` is not set."""
    sign, color = {"PASS": ("✓", "32"), "SKIPPED": ("–", "33")}.get(status, ("✗", "31"))
    if sys.stdout.isatty() and not os.environ.get("NO_COLOR"):
        return f"\x1b[1;{color}m{sign}\x1b[0m "
    return sign + " "


def cmd_check(name):
    root = pl.project_root()
    d = pl.instances_dir(root) / name
    if not d.is_dir():
        die(ui("pl_no_instance", name=name))
    inst = pl.load_instance(d)
    if inst.errors:
        for e in inst.errors:
            print(f"✗ {e}", file=sys.stderr)
        return STOP
    for secret in ensure_secret_placeholders(root, inst):
        print(ui("plr_secret_placeholder", name=secret, path=f".alespec-secrets/{SECRET_FILE}"))
    for point, cycle in missed_points(root, inst):
        print(ui("plr_missed_point", name=name, point=point, cycle=cycle,
                 cmd=f"python3 {rel(Path(__file__).resolve().parent, root)}/plugin-run.py --point {point} "
                     f"--cycle-dir {cycle} --only {name}"))
    if inst.code.type != "command":
        print(ui("plr_check_by_model", name=name, type=inst.code.type, path=rel(inst.code.entry, root)))
        return CONTINUE
    data = check_one(inst, root)
    print(f"{_mark(data['status'])}{name}: {data['status']} — {data['message']}")
    if data.get("instructions"):
        print(ui("plr_instructions_head"))
        for line in data["instructions"].splitlines():
            print("    | " + line)
    return CONTINUE if data["status"] in ("PASS", "SKIPPED") else STOP


def cmd_preflight(points):
    root = pl.project_root()
    # preflight checks the configuration and that the secrets exist, not the connection (a standalone
    # `check` does): the instances learn this from `AS_PLUGIN_PREFLIGHT=1`
    os.environ["AS_PLUGIN_PREFLIGHT"] = "1"
    legacy = pl.legacy_message(root)
    if legacy:
        die(legacy)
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
        print(f"  {_mark(data['status'])}{i.name} ({i.code.name}): {data['status']} — {data['message']}")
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
    ap.add_argument("--attempt", type=int, metavar="N", help=ui("plr_h_attempt"))
    ap.add_argument("--strict", action="store_true", help=ui("plr_h_strict"))
    ap.add_argument("--mark-stopped", action="store_true", help=ui("plr_h_mark_stopped"))
    ap.add_argument("--preflight", action="store_true", help=ui("plr_h_preflight"))
    ap.add_argument("--points", help=ui("plr_h_points"))
    ap.add_argument("--check", metavar="INSTANCE", help=ui("plr_h_check"))
    ap.add_argument("--accept-skip", metavar="INSTANCE", help=ui("plr_h_accept_skip"))
    ap.add_argument("--reason", help=ui("plr_h_reason"))
    ap.add_argument("--query", help=ui("plr_h_query"))
    args = ap.parse_args(argv)
    try:
        from secrets_env import load_secrets
        load_secrets(quiet=True)
    except SystemExit:
        raise
    except Exception:  # noqa: BLE001 — runs without loading secrets too (the plugin reads them itself)
        pass
    if args.check:
        return cmd_check(args.check)
    if args.preflight:
        pts = tuple(p.strip() for p in (args.points or ",".join(CI_POINTS)).split(",") if p.strip())
        unknown = [p for p in pts if p not in pl.POINT_NAMES]
        if unknown:
            die(ui("plr_point_not_runnable", point=", ".join(unknown), valid=", ".join(pl.POINT_NAMES)))
        return cmd_preflight(pts)
    if not args.point:
        ap.print_help(sys.stderr)
        return STOP
    legacy = pl.legacy_message()
    if legacy:
        die(legacy)
    if args.point not in pl.POINT_NAMES:
        die(ui("pl_point_unknown", point=args.point, where="--point", hint="", valid=", ".join(pl.POINT_NAMES)))
    if args.only and args.point not in FIXABLE_POINTS and not catch_up(args):
        die(ui("plr_only_not_here", point=args.point, valid=", ".join(FIXABLE_POINTS)))
    if args.attempt is not None and (args.point not in ATTEMPT_POINTS or args.attempt < 1):
        die(ui("plr_attempt_not_here", point=args.point, valid=", ".join(ATTEMPT_POINTS)))
    query = (args.query or "").strip()
    if args.query is not None and args.point not in QUERY_POINTS:
        die(ui("plr_query_not_here", point=args.point, valid=", ".join(QUERY_POINTS)))
    if args.point in QUERY_POINTS and not query and not args.resume:
        die(ui("plr_need_query", point=args.point))
    args.query = query or None
    if args.mark_stopped and args.point not in SOURCE_POINTS:
        die(ui("plr_mark_stopped_not_here", point=args.point, valid=", ".join(SOURCE_POINTS)))
    unknown = [n for n in args.only + ([args.accept_skip] if args.accept_skip else [])
               if not (pl.instances_dir() / n).is_dir()]
    if unknown:
        die(ui("pl_no_instance", name=", ".join(unknown)))
    if args.mark_stopped:
        return mark_stopped(args)
    if args.accept_skip:
        return accept_skip(args)
    return run_point(args)


if __name__ == "__main__":
    sys.exit(main())
