#!/usr/bin/env python3
"""A kiinduló állapotok (pillanatképek) előállítása a keret valódi futásával.

A fixture-projektből indul, és a lánc minden lépésében a keret skilljét futtatja a
`claude` CLI-vel (angol prompt, a megadott projekt-nyelv), az eset ellenőrzéseivel; a
zöld lépés után a projekt állapota a következő skill kiinduló állapota lesz
(`tests/states/<név>/<nyelv>.bundle`). A kör dolga frissíteni, ha egy keret-fájl
szerkezete változik (a T0 `T0/states/…` esetei jelzik az elavult állapotot).

    tests/tools/make_states.py --lang hu                 # a teljes lánc
    tests/tools/make_states.py --lang en --from 05-analyze
    tests/tools/make_states.py --lang hu --only fixture
"""

import argparse
import dataclasses
import shutil
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lib import matrix, t3core  # noqa: E402
from lib.cases import CaseContext, ProcessRegistry  # noqa: E402
from lib.config import FIXTURE, RESULTS  # noqa: E402
from lib.t3cases import CHAIN, PREPARE, SIDE_CHAIN  # noqa: E402


def make_fixture_state(lang, work):
    proj = work / "proj"
    if proj.exists():
        shutil.rmtree(proj)
    shutil.copytree(FIXTURE, proj)
    t3core.run_git(["init", "-q", "-b", "main"], cwd=proj)
    t3core.exclude_framework(proj)
    t3core.run_git(["add", "-A"], cwd=proj)
    t3core.run_git(["commit", "-q", "-m", "fixture"], cwd=proj)
    t3core.snapshot(proj, "fixture", lang)
    print(f"✓ fixture ({lang})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", required=True, choices=matrix.langs())
    ap.add_argument("--from", dest="start", help="a lánc ettől a lépéstől (a skill stem)")
    ap.add_argument("--only", help="csak ez a lépés (vagy `fixture`)")
    ap.add_argument("--keep", action="store_true", help="a munkamappa megtartása")
    ap.add_argument("--timeout", type=int, default=30 * 60,
                    help="lépésenkénti időkorlát másodpercben (az előállítás nem a 60 perces futás része)")
    args = ap.parse_args()
    work = Path(tempfile.mkdtemp(prefix=f"alespec-states-{args.lang}-"))
    logdir = RESULTS / "make-states"
    logdir.mkdir(parents=True, exist_ok=True)
    if args.only in (None, "fixture") and not args.start:
        make_fixture_state(args.lang, work)
        if args.only == "fixture":
            return 0
    steps = CHAIN + SIDE_CHAIN
    if args.start:
        names = [s.skill for s in steps]
        steps = steps[names.index(args.start):]
    if args.only:
        steps = [s for s in steps if s.skill == args.only]
    combo = matrix.Combo("claude", "en", args.lang)
    registry = ProcessRegistry()
    for step in steps:
        step = dataclasses.replace(step, timeout=max(step.timeout, args.timeout))
        t0 = time.monotonic()
        log = logdir / f"{args.lang}-{step.skill}.log"
        log.write_text("", encoding="utf-8")
        ctx = CaseContext(step, log, time.monotonic() + step.timeout + 600, registry)
        proj = work / f"proj-{step.skill}"
        remote = work / f"origin-{step.skill}.git" if step.remote else None
        meta = t3core.materialise(step.state, combo, proj, remote_dir=remote)
        env = {}
        if step.prepare:
            env.update(PREPARE[step.prepare](ctx, proj, meta, combo, work) or {})
        r = t3core.run_skill(ctx, step, combo, proj, meta, env_extra=env)
        meta_after = dict(meta)
        meta_after["cycle"] = t3core.find_cycle(proj) or meta.get("cycle", "")
        problems = t3core.run_checks(ctx, step, combo, proj, meta_after, output=r.stdout)
        dur = time.monotonic() - t0
        ctx.close(True)
        if problems:
            print(f"✗ {step.skill} ({args.lang}, {dur:.0f} s): " + " | ".join(problems))
            print(f"  napló: {log}  ·  munkamappa: {proj}")
            return 1
        if step.produces:
            t3core.snapshot(proj, step.produces, args.lang, cycle=meta_after["cycle"])
        print(f"✓ {step.skill} ({args.lang}, {dur:.0f} s) → {step.produces or '—'}")
    if not args.keep:
        shutil.rmtree(work, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
