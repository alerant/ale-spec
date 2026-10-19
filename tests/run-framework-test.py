#!/usr/bin/env python3
"""A keret saját tesztkészlete — egy belépési pont.

Rétegek, olcsótól a drágáig:
  T0  telepítési mátrix (fájlfa, frontmatter, hivatkozások, referencia-jegyzék, teljesség)
  T1  az `install.sh` ágai (bats); T1′ az `install.ps1` ágai (Pester, podman-konténerben)
  T2  betöltési próba a platformok valódi CLI-jével (felsorolás + subagent-indítás)
  T3  viselkedési próba a fixture-projekten, a keret kapuival

Használat:
  tests/run-framework-test.py --auto [--base main] [--plan <lista>]   # a kör zárása
  tests/run-framework-test.py --type smoke|regression|full            # kézi futtatás
  tests/run-framework-test.py --auto --dry-run --plan <lista>          # hatókör és becslés
  tests/run-framework-test.py --level 0 --accept                       # referencia-jegyzék

A szűkítő kapcsolók (`--level`, `--platform`, `--skill`, `--prompt-lang`,
`--project-lang`) csak a tesztkészlet fejlesztéséhez valók: az ilyen futás típusa `dev`,
és egy kör lezárásához nem érvényes.

Kilépési kód: 0 = nincs `fail` és nincs felmentés nélküli `skip`; 1 = van; 2 = hívási hiba.
A részletek: `improvements/framework-development.md`, 6. szakasz.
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

from lib import cases as cases_mod  # noqa: E402
from lib import config, deps, matrix, plan as plan_mod, runner, scope as scope_mod  # noqa: E402

LAYER_ALIASES = {"0": "T0", "1": "T1", "1p": "T1p", "2": "T2", "3": "T3", "e2e": "E2E",
                 "t0": "T0", "t1": "T1", "t1p": "T1p", "t2": "T2", "t3": "T3"}


def parse_args(argv):
    p = argparse.ArgumentParser(
        prog="run-framework-test.py",
        description="A keret saját tesztkészlete (T0–T3).",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--auto", action="store_true",
                      help="a hatókör a módosításból (git diff <base>... + munkafa + a terv paths: mezője)")
    mode.add_argument("--type", choices=("smoke", "regression", "full"),
                      help="kézi futtatás: smoke = T0+T1+T2, regression = smoke + érintett T3, full = minden")
    p.add_argument("--base", default="main", help="az összevetés alapja az --auto-hoz (alap: main)")
    p.add_argument("--plan", help="a kör listája (a ```framework-test blokkal); --auto mellett "
                                  "alapból a branch nevéből")
    p.add_argument("--dry-run", action="store_true",
                   help="csak a kiszámolt hatókört és a becsült időt írja ki")
    p.add_argument("--accept", action="store_true",
                   help="a T0 referencia-jegyzékének frissítése (csak --level 0 mellett)")
    dev = p.add_argument_group("szűkítés (csak a tesztkészlet fejlesztéséhez; a futás típusa `dev`)")
    dev.add_argument("--level", action="append", default=[],
                     help="réteg: 0, 1, 1p, 2, 3, e2e (ismételhető)")
    dev.add_argument("--platform", action="append", default=[])
    dev.add_argument("--skill", action="append", default=[], help="skill stem vagy név")
    dev.add_argument("--prompt-lang", action="append", default=[])
    dev.add_argument("--project-lang", action="append", default=[])
    p.add_argument("--lang", choices=("hu", "en"), default=None,
                   help="a végigfutás nyelvpárja (a prompt- és a projektnyelv azonos; alap: hu)")
    dev.add_argument("--model", help="a végigfutás modellje Haiku helyett (diagnózishoz)")
    args = p.parse_args(argv)
    if args.accept and args.level != ["0"]:
        p.error("az --accept csak --level 0 mellett használható")
    for lv in args.level:
        if lv.lower() not in LAYER_ALIASES:
            p.error(f"ismeretlen réteg: {lv} (lehetséges: 0, 1, 1p, 2, 3, e2e)")
    for plat in args.platform:
        if plat not in matrix.platforms():
            p.error(f"ismeretlen platform: {plat} (lehetséges: {', '.join(matrix.platforms())})")
    for lang in args.prompt_lang + args.project_lang:
        if lang not in matrix.langs():
            p.error(f"ismeretlen nyelv: {lang}")
    for sk in args.skill:
        if not deps.skill_by_ref(sk):
            p.error(f"ismeretlen skill: {sk}")
    return args


class Selection:
    """A szűkítés (fejlesztői futás) és az `--accept` — a réteg-modulok ezt kapják."""

    def __init__(self, args, plan):
        self.layers = {LAYER_ALIASES[x.lower()] for x in args.level}
        self.platforms = set(args.platform)
        self.skills = {deps.skill_by_ref(s) for s in args.skill}
        self.prompt_langs = set(args.prompt_lang)
        self.project_langs = set(args.project_lang)
        self.accept = args.accept
        self.e2e_lang = args.lang
        self.model = args.model
        self.base = args.base
        self.plan = plan

    @property
    def narrowed(self):
        return bool(self.layers or self.platforms or self.skills or self.prompt_langs
                    or self.project_langs or self.model)

    def lang_pairs(self):
        return [(a, b) for a, b in matrix.lang_pairs()
                if (not self.prompt_langs or a in self.prompt_langs)
                and (not self.project_langs or b in self.project_langs)]

    def combos(self):
        return [c for c in matrix.full_matrix()
                if (not self.platforms or c.platform in self.platforms)
                and (c.prompt_lang, c.project_lang) in self.lang_pairs()]

    def allows_platform(self, platform):
        return not self.platforms or platform in self.platforms

    def allows_skill(self, stem):
        return not self.skills or stem in self.skills


def git_out(*args):
    out = subprocess.run(["git", *args], cwd=config.ROOT, capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else ""


def extra_scope(extra):
    s = scope_mod.Scope()
    for entry in extra:
        layer, _, target = entry.partition(":")
        s.layers.add(layer)
        if layer in ("T2", "T3"):
            if target == "*":
                stems = set(deps.skills())
                agents = set(deps.agents())
            else:
                stems = {deps.skill_by_ref(target)} - {None}
                agents = {deps.agent_by_ref(target)} - {None}
            if layer == "T2":
                s.t2_skills |= stems
                s.t2_agents |= agents
                s.t2_platforms |= set(scope_mod.behaviour_platforms())
            else:
                s.t3_skills |= stems
        s.reasons.append(("terv: extra", entry))
    return s


def compute(args):
    """(típus, terv, a futtató számolta hatókör, a terv hatóköre, a futó hatókör, hiba)."""
    branch = plan_mod.current_branch()
    plan_path = args.plan
    if args.auto and not plan_path:
        plan_path = plan_mod.discover(branch)
        if not plan_path:
            return None, None, None, None, None, (
                f"az --auto futáshoz terv kell: a `{branch}` ág nem kör-ág, add meg: --plan <lista>")
    plan = None
    if plan_path:
        try:
            plan = plan_mod.load(plan_path)
        except plan_mod.PlanError as exc:
            return None, None, None, None, None, f"a terv hibás: {exc}"

    kind = "auto" if args.auto else args.type
    if args.auto:
        changed = scope_mod.changed_files(args.base)
        plan_files = scope_mod.expand_plan_paths(plan.paths) if plan else []
        computed = scope_mod.analyse(changed, plan_files, base=args.base)
        if plan:
            computed.outside_plan = [f for f in changed if not scope_mod.in_plan(f, plan.paths)]
    else:
        computed = scope_mod.by_type(args.type)
        if args.type == "regression":
            changed = scope_mod.changed_files(args.base)
            auto = scope_mod.analyse(changed, base=args.base)
            computed.t3_skills |= auto.t3_skills
            computed.reasons += auto.reasons
    plan_scope = None
    effective = computed
    if plan:
        plan_scope = scope_mod.by_type(plan.type) if plan.type != "auto" else scope_mod.Scope(layers=set(scope_mod.ALWAYS))
        plan_scope = plan_scope.union(extra_scope(plan.extra))
        effective = computed.union(plan_scope)
    return kind, plan, computed, plan_scope, effective, None


def matches_exemption(case_id, plan):
    if not plan:
        return None
    for ex in plan.skip_exemptions:
        if fnmatch.fnmatch(case_id, ex["name"]) or case_id == ex["name"]:
            return ex
    return None


def write_results(run_dir, data, records):
    (run_dir / "summary.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n",
                                          encoding="utf-8")
    lines = [f"# Keret-teszt — {data['run_id']}", ""]
    lines += [f"- **típus:** `{data['type']}`" + ("" if data["valid_for_closure"] else
              " — szűkített fejlesztői futás, kör lezárásához **nem érvényes**"),
              f"- **commit:** `{data['commit']}` (`{data['branch']}`)",
              f"- **piszkos fájlok a futáskor:** " + (", ".join(f"`{f}`" for f in data["dirty"]) or "nincs"),
              f"- **terv:** " + (f"`{data['plan']['path']}` (`type: {data['plan']['type']}`)" if data["plan"] else "nincs (`null`)"),
              f"- **mátrix:** {data['matrix']['formula']}",
              f"- **becsült idő:** {data['estimate_seconds'] / 60:.1f} perc; **tényleges:** "
              f"{data['duration_seconds'] / 60:.1f} perc",
              f"- **eredmény:** {data['counts']['pass']} pass · {data['counts']['fail']} fail · "
              f"{data['counts']['skip']} skip ({data['counts']['skip_exempted']} felmentve) → "
              f"**{'ZÖLD' if data['exit_code'] == 0 else 'PIROS'}** (kilépési kód {data['exit_code']})",
              ""]
    lines += ["## Hatókör", ""]
    lines.append(f"- **a futtató számolta:** {data['scope']['computed_text']}")
    if data["scope"].get("plan_text"):
        lines.append(f"- **a terv:** {data['scope']['plan_text']}")
    lines.append(f"- **ténylegesen futott:** {data['scope']['effective_text']}")
    if data["scope"].get("plan_narrower"):
        lines.append("- a terv szűkebb a számoltnál → a bővebb futott")
    if data["scope"]["computed"].get("outside_plan"):
        lines.append("- **a terv `paths:` mezőjén kívül módosított fájlok:** "
                     + ", ".join(f"`{f}`" for f in data["scope"]["computed"]["outside_plan"]))
    lines.append("")
    reasons = data["scope"]["effective"]["reasons"]
    if reasons:
        lines += ["### A hatókör okai", "", "| fájl | hatás |", "|---|---|"]
        for path, why in reasons[:200]:
            lines.append(f"| `{path}` | {why} |")
        if len(reasons) > 200:
            lines.append(f"| … | további {len(reasons) - 200} sor a `summary.json`-ban |")
        lines.append("")
    lines += ["## Kivétel", "", f"- `{config.LEGACY_PLATFORM}`: {config.LEGACY_REASON}.", ""]
    if data["missing_layers"]:
        lines += [f"- **még nincs megírva:** {', '.join(data['missing_layers'])} (`fail`)", ""]
    e2e_rows = [r for r in records if r["layer"] == "E2E" and "cost_usd" in (r.get("details") or {})]
    if e2e_rows:
        lines += ["## Végigfutás — költség és idő", "", "| lépés | állapot | USD | perc | modell |",
                  "|---|---|---|---|---|"]
        for r in e2e_rows:
            d = r["details"]
            total = r["id"].endswith("/total")
            name = "**összesen**" if total else f"`{r['id']}`"
            lines.append(f"| {name} | {r['status']} | {d['cost_usd']:.2f} | {d['seconds'] / 60:.1f} | "
                         f"{', '.join(d.get('models', [])) or '—'} |")
        lines.append("")
    bad = [r for r in records if r["status"] != "pass"]
    if bad:
        lines += ["## Nem zöld esetek", "", "| eset | állapot | ok | napló |", "|---|---|---|---|"]
        for r in bad:
            state = r["status"] + (" (felmentve: " + r["exemption"] + ")" if r.get("exemption") else "")
            lines.append(f"| `{r['id']}` | {state} | {r['reason'].replace('|', '/')} | "
                         f"{('`' + r['log'] + '`') if r.get('log') else '—'} |")
        lines.append("")
    by_layer = {}
    for r in records:
        by_layer.setdefault(r["layer"], {"pass": 0, "fail": 0, "skip": 0})[r["status"]] += 1
    lines += ["## Rétegenként", "", "| réteg | pass | fail | skip |", "|---|---|---|---|"]
    for layer in ("T0", "T1", "T1p", "T2", "T3", "E2E"):
        if layer in by_layer:
            c = by_layer[layer]
            lines.append(f"| {layer} | {c['pass']} | {c['fail']} | {c['skip']} |")
    lines.append("")
    (run_dir / "summary.md").write_text("\n".join(lines), encoding="utf-8")


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    kind, plan, computed, plan_scope, effective, error = compute(args)
    narrowed_kind = kind
    selection = Selection(args, plan)
    if selection.narrowed:
        narrowed_kind = "dev"
        if selection.layers and effective is not None:
            effective.layers = (effective.layers | (selection.layers & {"E2E"})) & selection.layers

    if error and not args.dry_run:
        kind = kind or ("auto" if args.auto else args.type)
    if error:
        print(f"✗ {error}")
        if args.dry_run:
            return 1
        return _record_plan_failure(args, error)

    plan_narrower = bool(plan_scope) and not plan_scope.covers(computed)
    cases, missing = cases_mod.collect(effective, selection)
    for layer in missing:
        cases.append(cases_mod.Case(id=f"{layer}/not-implemented", layer=layer,
                                    run=lambda ctx, l=layer: cases_mod.Result(
                                        "fail", f"a(z) {l} réteg még nincs megírva")))
    est = runner.estimate(cases)

    print(f"Keret-teszt — típus: {narrowed_kind}; terv: {plan.path if plan else '—'}")
    print(f"  mátrix: {matrix.formula()}")
    print(f"  a futtató számolta hatókör: {computed.describe()}")
    if plan_scope is not None:
        print(f"  a terv hatóköre: {plan_scope.describe()}")
        if plan_narrower:
            print("  a terv szűkebb a számoltnál → a bővebb fut")
    print(f"  ténylegesen fut: {effective.describe()}")
    if computed.outside_plan:
        print(f"  a terv paths: mezőjén kívül módosítva: {', '.join(computed.outside_plan)}")
    print(f"  esetek: {len(cases)}; becsült idő: {est / 60:.1f} perc"
          + (f"; még nincs megírva: {', '.join(missing)}" if missing else ""))
    if est > config.HARD_DEADLINE_SECONDS:
        print(f"  ⚠ a becslés meghaladja a 60 percet — a futás a határidőnél leáll")
    if "E2E" in effective.layers:
        from lib import e2e
        for line in e2e.describe(selection):
            print(f"  {line}")
    if args.dry_run:
        print("  okok:")
        for path, why in effective.reasons:
            print(f"    {path}: {why}")
        return 0

    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_id = f"{stamp}-{narrowed_kind}"
    run_dir = config.RESULTS / run_id
    cases_dir = run_dir / "cases"
    cases_dir.mkdir(parents=True, exist_ok=True)
    dirty = scope_mod.dirty_files()
    commit = git_out("rev-parse", "HEAD")
    started = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

    records, duration, stopped = runner.run_all(cases, cases_dir)
    notes = []
    for layer in ("T0", "T1", "T1p", "T2", "T3", "E2E"):
        mod = cases_mod.layer_module(layer) if layer in effective.layers else None
        if mod is not None and hasattr(mod, "finalize"):
            note = mod.finalize(records, selection, run_dir)
            if note:
                notes.append(note)
                print(f"  {note}")
    for r in records:                      # a nagy segédadat (pl. hash-ek) nem kell az összesítőbe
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

    data = {
        "run_id": run_id,
        "type": narrowed_kind,
        "valid_for_closure": narrowed_kind != "dev",
        "commit": commit,
        "branch": plan_mod.current_branch(),
        "dirty": dirty,
        "plan": {"path": plan.path, "type": plan.type} if plan else None,
        "base": args.base if args.auto or args.type == "regression" else None,
        "started": started,
        "duration_seconds": round(duration, 1),
        "estimate_seconds": round(est, 1),
        "hard_stop": stopped,
        "matrix": {"formula": matrix.formula(), "count": len(matrix.full_matrix())},
        "layers": sorted(effective.layers),
        "missing_layers": missing,
        "legacy_exception": {"platform": config.LEGACY_PLATFORM, "reason": config.LEGACY_REASON},
        "scope": {
            "computed": computed.as_dict(),
            "computed_text": computed.describe(),
            "plan": plan_scope.as_dict() if plan_scope else None,
            "plan_text": plan_scope.describe() if plan_scope else None,
            "plan_narrower": plan_narrower,
            "effective": effective.as_dict(),
            "effective_text": effective.describe(),
            "narrowing": {"layers": sorted(selection.layers), "platforms": sorted(selection.platforms),
                          "skills": sorted(selection.skills), "prompt_langs": sorted(selection.prompt_langs),
                          "project_langs": sorted(selection.project_langs)},
        },
        "counts": counts,
        "notes": notes,
        "exit_code": exit_code,
        "cases": records,
    }
    write_results(run_dir, data, records)
    _point_latest(run_dir)
    print(f"\n{counts['pass']} pass · {counts['fail']} fail · {counts['skip']} skip "
          f"({counts['skip_exempted']} felmentve) — {duration / 60:.1f} perc")
    print(f"Eredmény: {run_dir.relative_to(config.ROOT)}/summary.md (kilépési kód {exit_code})")
    return exit_code


def _point_latest(run_dir):
    latest = config.RESULTS / "latest"
    try:
        if latest.is_symlink() or latest.exists():
            latest.unlink()
        latest.symlink_to(run_dir.name)
    except OSError:
        (config.RESULTS / "latest.txt").write_text(run_dir.name + "\n", encoding="utf-8")


def _record_plan_failure(args, error):
    """Hiányzó vagy hibás terv: a futás `fail`, és az eredmény ezt rögzíti."""
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    kind = "auto" if args.auto else args.type
    run_dir = config.RESULTS / f"{stamp}-{kind}"
    run_dir.mkdir(parents=True, exist_ok=True)
    data = {"run_id": run_dir.name, "type": kind, "valid_for_closure": False,
            "commit": git_out("rev-parse", "HEAD"), "branch": plan_mod.current_branch(),
            "dirty": scope_mod.dirty_files(), "plan": {"path": args.plan, "type": None, "error": error},
            "exit_code": 1, "counts": {"pass": 0, "fail": 1, "skip": 0, "skip_exempted": 0},
            "cases": [{"id": "plan", "layer": "-", "status": "fail", "reason": error}]}
    (run_dir / "summary.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n",
                                          encoding="utf-8")
    (run_dir / "summary.md").write_text(f"# Keret-teszt — {run_dir.name}\n\n**PIROS:** {error}\n",
                                        encoding="utf-8")
    _point_latest(run_dir)
    print(f"Eredmény: {run_dir.relative_to(config.ROOT)}/summary.md (kilépési kód 1)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
