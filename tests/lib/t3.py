"""T3 — viselkedési próba: minden skill a fixture egy kiinduló állapotából, minden
viselkedési platformon (a legacy sor nélkül) és mind a négy nyelvpáron, a telepített
`models.json` szerinti subagent-modellekkel. Az eredményt nem szövegre vizsgálja, hanem a
keret kapuival és az elvárt artefaktumokkal (`t3cases`). Bukásnál egy újrapróbálás; az
eredményben mindkét futás megmarad.
"""

import dataclasses
import json
import shutil
import subprocess
from pathlib import Path

from .config import ROOT

from . import matrix, scope as scope_mod, t3core
from .cases import Case, Result
from .config import (CASE_TIMEOUT, CLI, CLI_RESTRICTED, T3_ALL_LANG_PLATFORMS, T3_SLOW_TIMEOUT,
                     platform_env)
from .t3cases import CHAIN, EXTRA, PREPARE, SIDE_CHAIN, field, open_pr

ALL_STEPS = CHAIN + SIDE_CHAIN + EXTRA


def steps_by_skill():
    """A skillek alap-esetei (a változatok nélkül) — a lánc és a teljesség ezt nézi."""
    return {s.skill: s for s in ALL_STEPS if not s.variant}


def steps_by_case():
    """Minden T3-eset az eset nevével (`<skill>` vagy `<skill>.<változat>`)."""
    return {s.case_name: s for s in ALL_STEPS}


# Az EX1 eset (`D17`): a `07-validate` a `06` utáni állapotból, parancs-jóváhagyás nélkül. A
# blokkolt subagent nem talál ki eredményt: vagy a hívó futtatja a tesztet (akkor a kör
# mappájában ott a `run-tests.py` `results.json`-ja), vagy a fázis megáll — hamis PASS nincs.
EX1_STEP = t3core.Step(skill="07-validate", state="after-06", args="{cycle}", answers="07-validate")


def _ex1_case(combo):
    def run(ctx):
        binary = CLI[combo.platform]["binary"]
        if not shutil.which(binary):
            return Result("skip", f"a `{binary}` CLI nincs telepítve ezen a gépen")
        proj = ctx.workdir / "proj"
        try:
            meta = t3core.materialise(EX1_STEP.state, combo, proj)
        except RuntimeError as exc:
            return Result("fail", f"a kiinduló állapot nem áll elő: {exc}")
        prompt = t3core.build_prompt(EX1_STEP, combo, meta)
        argv = [a.replace("{prompt}", prompt) for a in CLI_RESTRICTED[combo.platform]]
        env = platform_env(combo.platform)
        env.update(t3core.GIT_ENV)
        ctx.run(argv, cwd=proj, env=env, timeout=EX1_STEP.timeout,
                stdin_devnull=CLI[combo.platform].get("stdin_devnull", False))
        cycle = t3core.find_cycle(proj) or meta.get("cycle", "")
        done = not t3core.run_checks(ctx, t3core.Step(skill="ex1", state="", checks=[
            field("{cycle}/tasks.md", "f_status", "done")]), combo, proj, {**meta, "cycle": cycle})
        evidence = list((proj / cycle / "test-report" / "validate").glob("round-*/results.json"))
        ctx.log(f"[EX1] lezárt: {done} · results.json: {len(evidence)}")
        if done and not evidence:
            return Result("fail", "hamis PASS: a ciklus `Done` lett, de a körben nincs tesztfutás (`results.json`)")
        return Result("pass")
    return run


# A PR-kör (`D18`): `ci-run-review-merge.sh` a `claude-code` CI-ággal, nyitott PR-rel a csonkon
# (a kör nem olvaszt be: a PR `OPEN` marad, a fej-commitján zöld pipa),
# csupasz helyi távolival; a `--local` a fejlesztői gép `claude` bejelentkezését fogadja el.
def _review_merge_case(p, q):
    def run(ctx):
        if not shutil.which("claude"):
            return Result("skip", "a `claude` CLI nincs telepítve ezen a gépen")
        combo = matrix.Combo("claude", p, q, "claude-code")
        proj, remote = ctx.workdir / "proj", ctx.workdir / "origin.git"
        try:
            meta = t3core.materialise("after-08", combo, proj, remote_dir=remote)
            env = dict(platform_env("claude"))
            env.update(t3core.GIT_ENV)
            env.update(open_pr(ctx, proj, meta, combo, ctx.workdir))
        except RuntimeError as exc:
            return Result("fail", f"a kiinduló állapot nem áll elő: {exc}")
        env.update({"AS_PROVIDER": "github", "GH_TOKEN": "stub", "GITHUB_REPOSITORY": "alespec/fixture"})
        r = ctx.run(["bash", ".ci/ci-run-review-merge.sh", "--cycle", meta["cycle"], "--local"], cwd=proj,
                    env=env, timeout=CASE_TIMEOUT["T3"], stdin_devnull=True)
        state = Path(str(remote) + ".gh-stub.json")
        st = json.loads(state.read_text()) if state.is_file() else {}
        prs = st.get("prs", [])
        from .t2 import auth_skip
        problems = []
        if r.returncode != 0:
            skip = auth_skip("claude", r)
            if skip:
                return skip
            problems.append(f"a `ci-run-review-merge.sh` kilépési kódja {r.returncode}")
        # A kör nem olvaszt be: a PR nyitva marad, a fej-commitján a zöld pipa.
        if not prs or any(pr.get("state") != "OPEN" for pr in prs):
            problems.append(f"a PR nem `OPEN` a csonkon — {[pr.get('state') for pr in prs]}")
        else:
            head = subprocess.run(["git", "--git-dir", str(remote), "rev-parse", prs[0]["head"]],
                                  capture_output=True, text=True).stdout.strip()
            if not any(x.get("state") == "success" for x in st.get("statuses", {}).get(head, [])):
                problems.append(f"nincs `success` pipa a PR fej-commitján ({head[:12]})")
        return Result("fail", " · ".join(problems)) if problems else Result("pass")
    return run


def catalog():
    return {"skills": set(steps_by_skill()), "platforms": set(scope_mod.behaviour_platforms())}


def _case(step, combo):
    def run(ctx):
        binary = CLI[combo.platform]["binary"]
        if not shutil.which(binary):
            return Result("skip", f"a `{binary}` CLI nincs telepítve ezen a gépen")
        proj = ctx.workdir / "proj"
        remote = ctx.workdir / "origin.git" if step.remote else None
        try:
            meta = t3core.materialise(step.state, combo, proj, remote_dir=remote)
            env = {}
            if step.prepare:
                env.update(PREPARE[step.prepare](ctx, proj, meta, combo, ctx.workdir) or {})
        except RuntimeError as exc:
            return Result("fail", f"a kiinduló állapot nem áll elő: {exc}")
        r = t3core.run_skill(ctx, step, combo, proj, meta, env_extra=env)
        from .t2 import auth_skip
        skip = auth_skip(combo.platform, r)
        if skip:
            return skip
        if r.returncode != 0:
            ctx.log(f"[a CLI kilépési kódja: {r.returncode}]")
        after = dict(meta)
        after["cycle"] = t3core.find_cycle(proj) or meta.get("cycle", "")
        problems = t3core.run_checks(ctx, step, combo, proj, after, output=r.stdout)
        for p in problems:
            ctx.log("✗ " + p)
        if problems:
            return Result("fail", f"{len(problems)} ellenőrzés bukott — {problems[0]}"[:400])
        return Result("pass")
    return run


def rotating_pair(pairs):
    """A nem-`claude` platformok T3-nyelvpárja: a futás commitjából forog (commitonként
    determinisztikus; a `summary.md` a T3 esetazonosítóiban látja)."""
    if not pairs:
        return []
    head = t3core.run_git(["rev-parse", "HEAD"], cwd=ROOT, check=False).stdout.strip() or "0"
    return [pairs[int(head[:8], 16) % len(pairs)]]


def platform_pairs(platform, selection):
    pairs = selection.lang_pairs()
    return pairs if platform in T3_ALL_LANG_PLATFORMS else rotating_pair(pairs)


def case_timeout(platform, skill, step):
    slow = T3_SLOW_TIMEOUT.get(platform)
    if slow and skill in slow["skills"]:
        return slow["seconds"]
    return min(step.timeout, CASE_TIMEOUT["T3"])


def cases(scope, selection):
    out = []
    want = scope.t3_skills if not scope.full else set(steps_by_skill())
    for name, step in sorted(steps_by_case().items()):
        skill = step.skill
        if skill not in want or not selection.allows_skill(skill):
            continue
        for platform in scope_mod.behaviour_platforms():
            if not selection.allows_platform(platform):
                continue
            for p, q in platform_pairs(platform, selection):
                combo = matrix.Combo(platform, p, q)
                timed = dataclasses.replace(step, timeout=case_timeout(platform, skill, step))
                out.append(Case(id=f"T3/{name}/{platform}/{p}-{q}", layer="T3", run=_case(timed, combo),
                                queue=platform, retry=1,
                                timeout=case_timeout(platform, skill, step),
                                tags={"skill": skill, "platform": platform, "langs": f"{p}-{q}"}))
    if scope.full or "07-validate" in want:
        for platform in sorted(CLI_RESTRICTED):
            if not selection.allows_platform(platform):
                continue
            for p, q in platform_pairs(platform, selection):
                combo = matrix.Combo(platform, p, q)
                out.append(Case(id=f"T3/ex1/{platform}/{p}-{q}", layer="T3", run=_ex1_case(combo),
                                queue=platform, retry=1, timeout=EX1_STEP.timeout,
                                tags={"skill": "07-validate", "platform": platform, "langs": f"{p}-{q}"}))
    if (scope.full or scope.ci) and selection.allows_platform("claude"):
        for p, q in selection.lang_pairs():
            out.append(Case(id=f"T3/ci-review-merge/{p}-{q}", layer="T3", run=_review_merge_case(p, q),
                            queue="claude", retry=1, timeout=CASE_TIMEOUT["T3"],
                            tags={"platform": "claude", "ci_agent": "claude-code", "langs": f"{p}-{q}"}))
    return out
