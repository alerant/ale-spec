#!/usr/bin/env python3
"""The framework's own test suite — one entry point.

Layers:
  T0   installation matrix (file tree, frontmatter, references, reference manifest, the
       scripts' branches, completeness) — token-free
  T1   the branches of `install.sh` (bats); T1′ the branches of `install.ps1` (Pester, in a
       podman container) — token-free
  E2E  the end-to-end run: one development cycle with the `claude` CLI, with Haiku, low
       effort, in a throwaway project built for the run, with seven branches — uses tokens

Types: `targeted` = the T0 / T1 / T1′ cases that the round's diff can affect (the closing run of
a round, `tests/lib/targeted.py`); `auto` = the full matrix, T0 + T1 + T1′; `e2e` = the full matrix
+ the end-to-end run (with a `type: e2e` plan: the targeted cases + the end-to-end run). `auto`
and `e2e` are manual runs — a round closes with the targeted run.

Usage:
  tests/run-framework-test.py --auto [--plan <list>]             # closing a round: the targeted run (+ e2e if the plan asks)
  tests/run-framework-test.py --type targeted [--since <rev>]   # targeted run without a plan
  tests/run-framework-test.py --type auto|e2e [--lang hu|en]    # manual run, the full matrix
  tests/run-framework-test.py --auto --dry-run --plan <list>     # the layers, the chain and the estimate
  tests/run-framework-test.py --type auto --level 0 --accept     # reference manifest
  tests/run-framework-test.py --testmo-live [--lang hu|en]       # the live Testmo branch (needs TESTMO_TOKEN)

The narrowing switches (`--level`, `--skill`, `--model`, `--prompt-lang`, `--project-lang`)
are only for developing the test suite: such a run's type is `dev`, and it is not valid for
closing a round.

The live Testmo branch (`--testmo-live`) is the end-to-end run's `00`–`07` chain in its own
workspace, with two instances of the `testmo` factory plugin against the lab instance (`e2e.py`,
"the live Testmo branch"). Only this switch and the `TESTMO_TOKEN` environment variable start it —
without the variable the runner stops with `exit 2` before calling Testmo; the run's type is
`testmo-live`, not valid for closing a round.

Exit code: 0 = no `fail` and no unexempted `skip`; 1 = there is; 2 = usage error.
Details: `improvements/framework-development.md`, section 6.
"""

import argparse
import datetime as dt
import fnmatch
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

# The installer records the machine's installations in its clone's `history` file: the tests (T0
# installs from the real repository) switch this off; the cases measuring the list switch it on
# themselves, on a copy of the source.
os.environ["ALESPEC_NO_HISTORY"] = "1"

from lib import cases as cases_mod  # noqa: E402
from lib import config, deps, matrix, plan as plan_mod, runner  # noqa: E402

LAYER_ALIASES = {"0": "T0", "1": "T1", "1p": "T1p", "e2e": "E2E", "t0": "T0", "t1": "T1", "t1p": "T1p"}
TYPE_LAYERS = {"targeted": ("T0", "T1", "T1p"), "auto": ("T0", "T1", "T1p"),
               "e2e": ("T0", "T1", "T1p", "E2E")}
LAYER_NAMES = {"T0": "T0", "T1": "T1", "T1p": "T1′", "E2E": "end-to-end run (E2E)"}


def parse_args(argv):
    p = argparse.ArgumentParser(
        prog="run-framework-test.py",
        description="The framework's own test suite (T0, T1, T1′, end-to-end run).",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--auto", action="store_true",
                      help="closing a round: the targeted run (+ the end-to-end run with a `type: e2e` plan)")
    mode.add_argument("--type", choices=tuple(TYPE_LAYERS),
                      help="manual run: targeted = the cases of the round's diff; auto = the full matrix "
                           "T0+T1+T1′ (token-free); e2e = auto + the end-to-end run")
    mode.add_argument("--testmo-live", action="store_true",
                      help="the live Testmo branch: the end-to-end run's 00–07 chain with the testmo plugin against "
                           "the lab instance (needs the TESTMO_TOKEN environment variable)")
    p.add_argument("--base", default="main",
                   help="the base of the content diff when the reference manifest differs (default: main)")
    p.add_argument("--plan", help="the round's list (with the ```framework-test block); with --auto "
                                  "derived from the branch name by default")
    p.add_argument("--since", help="the targeted run's base (default: git merge-base HEAD main)")
    p.add_argument("--only", help=argparse.SUPPRESS)          # the baseline run: a file of case IDs
    p.add_argument("--no-baseline", action="store_true", help=argparse.SUPPRESS)
    p.add_argument("--dry-run", action="store_true",
                   help="only print the layers, the end-to-end chain and the estimated time")
    p.add_argument("--accept", action="store_true",
                   help="update the T0 reference manifest (only with --level 0)")
    dev = p.add_argument_group("narrowing (only for developing the test suite; the run's type is `dev`)")
    dev.add_argument("--level", action="append", default=[],
                     help="layer: 0, 1, 1p, e2e (repeatable)")
    dev.add_argument("--skill", action="append", default=[],
                     help="the end-to-end steps: the named skill with its ancestors (stem or name)")
    dev.add_argument("--prompt-lang", action="append", default=[], help="the T0/T1 matrix: prompt language")
    dev.add_argument("--project-lang", action="append", default=[], help="the T0/T1 matrix: project language")
    p.add_argument("--lang", choices=("hu", "en"), default=None,
                   help="the end-to-end run's language pair (prompt and project language are the same; default: hu)")
    dev.add_argument("--model", help="the end-to-end run's model instead of Haiku (for diagnosis)")
    args = p.parse_args(argv)
    if args.accept and args.level != ["0"]:
        p.error("--accept can only be used with --level 0")
    for lv in args.level:
        if lv.lower() not in LAYER_ALIASES:
            p.error(f"unknown layer: {lv} (possible: 0, 1, 1p, e2e)")
    for lang in args.prompt_lang + args.project_lang:
        if lang not in matrix.langs():
            p.error(f"unknown language: {lang}")
    for sk in args.skill:
        if not deps.skill_by_ref(sk):
            p.error(f"unknown skill: {sk}")
    return args


class Selection:
    """The narrowing (developer run) and `--accept` — the layer modules get this."""

    def __init__(self, args, plan):
        self.layers = {LAYER_ALIASES[x.lower()] for x in args.level}
        self.skills = {deps.skill_by_ref(s) for s in args.skill}
        self.prompt_langs = set(args.prompt_lang)
        self.project_langs = set(args.project_lang)
        self.accept = args.accept
        self.e2e_lang = args.lang
        self.model = args.model
        self.testmo_live = bool(getattr(args, "testmo_live", False))
        self.base = args.base
        self.plan = plan

    @property
    def narrowed(self):
        return bool(self.layers or self.skills or self.prompt_langs
                    or self.project_langs or self.model)

    def lang_pairs(self):
        return [(a, b) for a, b in matrix.lang_pairs()
                if (not self.prompt_langs or a in self.prompt_langs)
                and (not self.project_langs or b in self.project_langs)]

    def combos(self):
        return [c for c in matrix.full_matrix() if (c.prompt_lang, c.project_lang) in self.lang_pairs()]


def git_out(*args):
    out = subprocess.run(["git", *args], cwd=config.ROOT, capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else ""


def dirty_files():
    # not with `git_out`: its `strip()` would also cut the leading space of the first ` M` line
    r = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=config.ROOT,
                       capture_output=True, text=True)
    out = r.stdout if r.returncode == 0 else ""
    return sorted(line[3:].split(" -> ")[-1] for line in out.splitlines() if line.strip())


# The kept work folders of failed cases (`alespec-ft-*`, the end-to-end run's `alespec-e2e-*`)
# stay for debugging — but that can be up to 144 full installations per run: the next run deletes
# the old ones when it starts (it does not touch the fresher folders of a parallel run).
STALE_WORKDIR_SECONDS = 30 * 60


def prune_stale_workdirs():
    import shutil
    import tempfile
    import time
    now = time.time()
    for pattern in ("alespec-ft-*", "alespec-e2e-*"):
        for d in Path(tempfile.gettempdir()).glob(pattern):
            try:
                if d.is_dir() and now - d.stat().st_mtime > STALE_WORKDIR_SECONDS:
                    shutil.rmtree(d, ignore_errors=True)
            except OSError:
                pass


def compute(args):
    """(type, plan, layers, error): `--auto` from the plan's `type:` field, `--type` from the switch."""
    branch = plan_mod.current_branch()
    plan_path = args.plan
    if args.auto and not plan_path:
        plan_path = plan_mod.discover(branch)
        if not plan_path:
            return None, None, None, (
                f"an --auto run needs a plan: the `{branch}` branch is not a round branch, give one: --plan <list>")
    plan = None
    if plan_path:
        try:
            plan = plan_mod.load(plan_path)
        except plan_mod.PlanError as exc:
            return None, None, None, f"the plan is invalid: {exc}"
    if getattr(args, "testmo_live", False):
        return "e2e", plan, {"E2E"}, None
    kind = plan.type if args.auto else args.type
    return kind, plan, set(TYPE_LAYERS[kind]), None


def targeted_kind(args, kind):
    """Is the selection targeted? `--auto` always (the plan is `targeted` or `e2e`), and
    `--type targeted`."""
    return bool(args.auto or kind == "targeted") and not args.only


def describe_layers(layers):
    return "; ".join(LAYER_NAMES[x] for x in ("T0", "T1", "T1p", "E2E") if x in layers) or "—"


def matches_exemption(case_id, plan):
    if not plan:
        return None
    for ex in plan.skip_exemptions:
        if fnmatch.fnmatch(case_id, ex["name"]) or case_id == ex["name"]:
            return ex
    return None


def e2e_table(records):
    """The end-to-end table of `summary.md`: the cost and the time per step and in total. A retried
    step is marked, with the cost of both attempts; the total row is the run's full cost (the first
    attempts and the retry budget together), with the retries' share and the two budgets."""
    rows = [r for r in records if r["layer"] == "E2E" and "cost_usd" in (r.get("details") or {})]
    if not rows:
        return []
    lines = ["## End-to-end run — cost and time", "", "| step | status | USD | min | model |",
             "|---|---|---|---|---|"]
    retried = []
    for r in rows:
        d = r["details"]
        if r["id"].endswith("/total"):
            retry = d.get("retry_cost_usd")
            name = "**total**"
            if d.get("retry_budget_usd") is not None:
                name += f" (budget: {d.get('budget_usd', 0):.2f} + {d['retry_budget_usd']:.2f} retry)"
            cost = (f"{d['cost_usd'] + retry:.2f} (of which retry {retry:.2f})" if retry is not None
                    else f"{d['cost_usd']:.2f}")
            lines.append(f"| {name} | {r['status']} | {cost} | {d['seconds'] / 60:.1f} | — |")
            continue
        attempts = d.get("attempts") or []
        name, state, cost = f"`{r['id']}`", r["status"], f"{d['cost_usd']:.2f}"
        if len(attempts) > 1:
            parts = " + ".join(f"{a.get('cost_usd', 0):.2f}" for a in attempts)
            name += " ↻ retried"
            state += f" (on attempt {len(attempts)})" if r["status"] == "pass" else f" ({len(attempts)} attempts)"
            cost += f" ({parts})"
            retried.append(f"`{r['id'].rsplit('/', 1)[-1]}` ({r['status']}; {parts} USD)")
        elif attempts:
            state += " (retry not started)"
        lines.append(f"| {name} | {state} | {cost} | {d['seconds'] / 60:.1f} | "
                     f"{', '.join(d.get('models', [])) or '—'} |")
    lines.append("")
    lines += [f"- **retried steps:** {', '.join(retried) if retried else 'none'}", ""]
    return lines


def write_results(run_dir, data, records):
    (run_dir / "summary.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n",
                                          encoding="utf-8")
    lines = [f"# Framework test — {data['run_id']}", ""]
    lines += [f"- **type:** `{data['type']}`" + ("" if data["valid_for_closure"] else
              " — narrowed developer run, **not valid** for closing a round"),
              f"- **commit:** `{data['commit']}` (`{data['branch']}`)",
              f"- **dirty files at run time:** " + (", ".join(f"`{f}`" for f in data["dirty"]) or "none"),
              f"- **plan:** " + (f"`{data['plan']['path']}` (`type: {data['plan']['type']}`)" if data["plan"] else "none (`null`)"),
              f"- **layers:** {data['layers_text']}",
              f"- **matrix (T0, T1):** {data['matrix']['formula']}",
              f"- **estimated time:** {data['estimate_seconds'] / 60:.1f} min; **actual:** "
              f"{data['duration_seconds'] / 60:.1f} min",
              f"- **result:** {data['counts']['pass']} pass · {data['counts']['fail']} fail · "
              f"{data['counts']['skip']} skip ({data['counts']['skip_exempted']} exempted) → "
              f"**{'GREEN' if data['exit_code'] == 0 else 'RED'}** (exit code {data['exit_code']})",
              ""]
    if data["plan"] and data["plan"].get("warnings"):
        lines += ["## Plan warnings", ""] + [f"- {w}" for w in data["plan"]["warnings"]] + [""]
    if data["missing_layers"]:
        lines += [f"- **not implemented yet:** {', '.join(data['missing_layers'])} (`fail`)", ""]
    t = data.get("targeted")
    if t:
        lines += ["## Targeted selection", "",
                  f"- **base:** `{t['base'][:10]}` → `{t['head'][:10]}` (+ the working tree)",
                  f"- **changed files:** {len(t['files'])}" + (f"; unmapped: {', '.join(t['unmapped'])}"
                                                             if t["unmapped"] else ""), ""]
    b = data.get("baseline")
    if b:
        lines += ["## Failures: own and inherited", "",
                  f"Rerun on the round's starting commit `{b['base'][:10]}`: {b['note']}.", "",
                  "- **own:** " + (", ".join(f"`{x}`" for x in b["own"]) or "none"),
                  "- **inherited:** " + (", ".join(f"`{x}`" for x in b["inherited"]) or "none"), ""]
    lines += e2e_table(records)
    bad = [r for r in records if r["status"] != "pass"]
    if bad:
        lines += ["## Cases not green", "", "| case | status | reason | log |", "|---|---|---|---|"]
        for r in bad:
            state = r["status"] + (" (exempted: " + r["exemption"] + ")" if r.get("exemption") else "")
            lines.append(f"| `{r['id']}` | {state} | {r['reason'].replace('|', '/')} | "
                         f"{('`' + r['log'] + '`') if r.get('log') else '—'} |")
        lines.append("")
    by_layer = {}
    for r in records:
        by_layer.setdefault(r["layer"], {"pass": 0, "fail": 0, "skip": 0})[r["status"]] += 1
    lines += ["## Per layer", "", "| layer | pass | fail | skip |", "|---|---|---|---|"]
    for layer in ("T0", "T1", "T1p", "E2E"):
        if layer in by_layer:
            c = by_layer[layer]
            lines.append(f"| {LAYER_NAMES[layer]} | {c['pass']} | {c['fail']} | {c['skip']} |")
    lines.append("")
    (run_dir / "summary.md").write_text("\n".join(lines), encoding="utf-8")


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    if args.testmo_live and not os.environ.get("TESTMO_TOKEN"):
        print("✗ --testmo-live needs the TESTMO_TOKEN environment variable (the Testmo API token; e.g. "
              "`export TESTMO_TOKEN=\"$(sed -n 's/^TESTMO_TOKEN=//p' secrets/testmo-api-key)\"`) — Testmo was not called")
        return 2
    kind, plan, layers, error = compute(args)
    if error:
        print(f"✗ {error}")
        if args.dry_run:
            return 1
        return _record_plan_failure(args, error)
    selection = Selection(args, plan)
    if selection.layers:
        layers = set(selection.layers)
    targeted = targeted_kind(args, kind) and not selection.testmo_live
    # the run's type: what it actually runs (`e2e` if the end-to-end run is in it); `dev` when narrowed
    run_kind = "dev" if selection.narrowed else ("e2e" if "E2E" in layers else
                                                  ("targeted" if targeted else "auto"))
    if selection.testmo_live:
        run_kind = "testmo-live"
    if args.only:
        run_kind = "baseline"

    cases, missing = cases_mod.collect(layers, selection)
    tsel = None
    if targeted:
        from lib import targeted as targeted_mod
        tsel = targeted_mod.select(args.since)
        e2e_cases = [c for c in cases if c.layer == "E2E"]
        cases = tsel.apply([c for c in cases if c.layer != "E2E"]) + e2e_cases
        for c in e2e_cases:
            tsel.reasons[c.id] = ["the plan asks for the end-to-end run (`type: e2e`)"]
        missing = [m for m in missing if m == "E2E"]
    if args.only:
        wanted = set(Path(args.only).read_text(encoding="utf-8").split())
        cases = [c for c in cases if c.id in wanted]
    for layer in missing:
        cases.append(cases_mod.Case(id=f"{layer}/not-implemented", layer=layer,
                                    run=lambda ctx, l=layer: cases_mod.Result(
                                        "fail", f"the {l} layer is not implemented yet")))
    est = runner.estimate(cases)

    print(f"Framework test — type: {run_kind}; plan: {plan.path + f' (type: {plan.type})' if plan else '—'}")
    for w in (plan.warnings if plan else []):
        print(f"  ⚠ plan: {w}")
    print(f"  layers: {describe_layers(layers)}")
    if layers & {"T0", "T1", "T1p"}:
        print(f"  matrix (T0, T1): {matrix.formula()}")
    print(f"  cases: {len(cases)}; estimated time: {est / 60:.1f} min"
          + (f"; not implemented yet: {', '.join(missing)}" if missing else ""))
    if est > config.HARD_DEADLINE_SECONDS:
        print(f"  ⚠ the estimate exceeds 60 minutes — the run stops at the deadline")
    if tsel is not None:
        print(f"  targeted: base `{tsel.base[:10]}` → `{tsel.head[:10]}` (+ working tree); "
              f"{len(tsel.files)} changed file(s), {len(cases)} case(s)")
        for f in tsel.unmapped:
            print(f"  ⚠ unmapped: {f} (the static gates run for it)")
        if args.dry_run:
            for c in cases:
                print(f"    {c.id} — {'; '.join(tsel.reasons.get(c.id, []))}")
            if not cases:
                print("    (no case: only the round's own files changed)")
    if "E2E" in layers:
        from lib import e2e
        for line in e2e.describe(selection):
            print(f"  {line}")
    if args.dry_run:
        return 0

    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_id = f"{stamp}-{run_kind}"
    run_dir = config.RESULTS / run_id
    cases_dir = run_dir / "cases"
    cases_dir.mkdir(parents=True, exist_ok=True)
    dirty = dirty_files()
    commit = git_out("rev-parse", "HEAD")
    started = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

    prune_stale_workdirs()
    records, duration, stopped = runner.run_all(cases, cases_dir)
    notes = []
    for layer in cases_mod.LAYERS:
        mod = cases_mod.layer_module(layer) if layer in layers else None
        if mod is not None and hasattr(mod, "finalize"):
            note = mod.finalize(records, selection, run_dir)
            if note:
                notes.append(note)
                print(f"  {note}")
    for r in records:                      # the bulky helper data (e.g. hashes) is not needed in the summary
        (r.get("details") or {}).pop("hashes", None)
    counts = {"pass": 0, "fail": 0, "skip": 0, "skip_exempted": 0}
    for r in records:
        counts[r["status"]] += 1
        if r["status"] == "skip":
            ex = matches_exemption(r["id"], plan)
            if ex:
                r["exemption"] = ex["reason"]
                counts["skip_exempted"] += 1
    unexempted_skip = counts["skip"] - counts["skip_exempted"]
    exit_code = 0 if counts["fail"] == 0 and unexempted_skip == 0 and not stopped else 1
    baseline = None
    if tsel is not None and counts["fail"] and not args.no_baseline:
        baseline = run_baseline(tsel, records, run_dir)
        print(f"  baseline on `{tsel.base[:10]}`: {baseline.get('note')}")

    data = {
        "run_id": run_id,
        "type": run_kind,
        "valid_for_closure": run_kind not in ("dev", "testmo-live"),
        "commit": commit,
        "branch": plan_mod.current_branch(),
        "dirty": dirty,
        "plan": {"path": plan.path, "type": plan.type, "warnings": plan.warnings} if plan else None,
        "started": started,
        "duration_seconds": round(duration, 1),
        "estimate_seconds": round(est, 1),
        "hard_stop": stopped,
        "matrix": {"formula": matrix.formula(), "count": len(matrix.full_matrix())},
        "layers": sorted(layers),
        "layers_text": describe_layers(layers),
        "missing_layers": missing,
        "narrowing": {"layers": sorted(selection.layers), "skills": sorted(selection.skills),
                      "prompt_langs": sorted(selection.prompt_langs),
                      "project_langs": sorted(selection.project_langs), "model": selection.model},
        "e2e_lang": e2e_lang(selection) if "E2E" in layers else None,
        "counts": counts,
        "targeted": tsel.as_dict() if tsel is not None else None,
        "baseline": baseline,
        "notes": notes,
        "exit_code": exit_code,
        "cases": records,
    }
    write_results(run_dir, data, records)
    _point_latest(run_dir)
    print(f"\n{counts['pass']} pass · {counts['fail']} fail · {counts['skip']} skip "
          f"({counts['skip_exempted']} exempted) — {duration / 60:.1f} min")
    print(f"Result: {run_dir.relative_to(config.ROOT)}/summary.md (exit code {exit_code})")
    return exit_code


def run_baseline(tsel, records, run_dir):
    """The failed cases of a targeted run, rerun on the round's starting commit: the base's
    source from `git archive` in a temporary folder (no worktree is registered), with today's
    test code (`tests/` copied over it). Returns the split: own / inherited failures."""
    import shutil
    import tarfile
    import tempfile
    from lib import targeted as targeted_mod
    failed = [r["id"] for r in records if r["status"] == "fail"]
    tmp = Path(tempfile.mkdtemp(prefix="alespec-ft-base-"))
    try:
        arch = subprocess.run(["git", "archive", "--format=tar", tsel.base], cwd=config.ROOT,
                              capture_output=True)
        if arch.returncode != 0:
            return {"base": tsel.base, "own": failed, "inherited": [],
                    "note": "the base could not be extracted — every failure counts as the round's own"}
        import io
        with tarfile.open(fileobj=io.BytesIO(arch.stdout)) as tar:
            tar.extractall(tmp, filter="data")
        shutil.rmtree(tmp / "tests", ignore_errors=True)
        shutil.copytree(config.ROOT / "tests", tmp / "tests",
                        ignore=shutil.ignore_patterns("results", "__pycache__"))
        ids = tmp / "baseline-cases.txt"
        ids.write_text("\n".join(failed) + "\n", encoding="utf-8")
        subprocess.run([sys.executable, str(tmp / "tests" / "run-framework-test.py"), "--type", "auto",
                        "--only", str(ids), "--no-baseline"], cwd=tmp, capture_output=True, text=True,
                       timeout=config.HARD_DEADLINE_SECONDS)
        summaries = sorted((tmp / "tests" / "results").glob("*-baseline/summary.json"))
        base_records = json.loads(summaries[-1].read_text(encoding="utf-8"))["cases"] if summaries else []
        (run_dir / "baseline.json").write_text(json.dumps(base_records, indent=1, ensure_ascii=False) + "\n",
                                               encoding="utf-8")
        own, inherited = targeted_mod.split_failures(records, base_records)
        return {"base": tsel.base, "own": own, "inherited": inherited,
                "note": f"{len(own)} own, {len(inherited)} inherited failure(s)"}
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        return {"base": tsel.base, "own": failed, "inherited": [],
                "note": f"the baseline run failed ({exc}) — every failure counts as the round's own"}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def e2e_lang(selection):
    from lib import e2e
    return e2e.lang_of(selection)


def _point_latest(run_dir):
    latest = config.RESULTS / "latest"
    try:
        if latest.is_symlink() or latest.exists():
            latest.unlink()
        latest.symlink_to(run_dir.name)
    except OSError:
        (config.RESULTS / "latest.txt").write_text(run_dir.name + "\n", encoding="utf-8")


def _record_plan_failure(args, error):
    """A missing or invalid plan: the run is `fail`, and the result records it."""
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    kind = "auto" if args.auto else args.type
    run_dir = config.RESULTS / f"{stamp}-{kind or 'auto'}"
    run_dir.mkdir(parents=True, exist_ok=True)
    data = {"run_id": run_dir.name, "type": kind, "valid_for_closure": False,
            "commit": git_out("rev-parse", "HEAD"), "branch": plan_mod.current_branch(),
            "dirty": dirty_files(), "plan": {"path": args.plan, "type": None, "error": error},
            "exit_code": 1, "counts": {"pass": 0, "fail": 1, "skip": 0, "skip_exempted": 0},
            "cases": [{"id": "plan", "layer": "-", "status": "fail", "reason": error}]}
    (run_dir / "summary.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n",
                                          encoding="utf-8")
    (run_dir / "summary.md").write_text(f"# Framework test — {run_dir.name}\n\n**RED:** {error}\n",
                                        encoding="utf-8")
    _point_latest(run_dir)
    print(f"Result: {run_dir.relative_to(config.ROOT)}/summary.md (exit code 1)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
