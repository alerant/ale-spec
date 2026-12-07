#!/usr/bin/env python3
"""A pont-futtató: egy pont bekötött plugin-példányainak futtatása, sorrendben, és a pont
következménye — egy forrásból, a fejlesztő gépén és a központi CI-ben is.

Egy ponton (pl. `validate_scan`) tetszőleges számú példány fut, a configjuk `priority`-je
szerint (a kisebb előbb, alap 10; egyenlőnél a példány neve), majd a pont takarításai
(`teardown`, ugyanígy rendezve). A futtató minden példánynak megírja a bemenetét
(`<out_dir>/input.json`), és a választ (`<out_dir>/result.json`) a szerződéshez méri: az
érvénytelen válasz `FAIL_FATAL`. A bemenet a ciklust is leírja (`cycle`): a három
validate-ponton a kört (`cycle.round`), és ha a ciklus mappájában van `plan.md`, a
`TS-NN` forgatókönyveket (`cycle.scenarios`) és a teszt-függvény → `TC-` / `TS-` párokat
(`cycle.test_cases`); a megállás-ágon (`--stopped`) a pont `point.stopped: true`.

**A típusok.** A `command` példányt a futtató maga indítja (`run.py`, a példány `timeout`-
jával; a túllépés `FAIL_FATAL`). Az `mcp` / `agent` példányt a modell hívja: a futtató az
első ilyennél megáll (`exit 3`), kiírja, kit kell hívni (a belépési pont, a példány
`instructions.md`-je, a bemenet, a válasz helye; az `agent`-nél az alágens neve), és a
modell a hívás után `--resume`-mal folytatja — így a `priority`-sorrend típustól függetlenül
pontos. A futás állapota a pont mappájában áll (`plugin-run.json`), egy megszakadt munkamenet
után is folytatható. `--no-model` mellett (a CI shell-lépése) az `mcp` / `agent` példány
`SKIPPED` („no model in this context”); a CI-ben (`alespec_plugin.in_ci()`) a
`plugin_settings.skip_in_ci: true` `mcp` / `agent` példány modellhívás nélkül `SKIPPED`.

**A válasz `warnings` mezője** (nem kötelező, bármely státusz mellett): minden szövege egy
`⚠ <példány>: <szöveg>` sor a kimenetben, és a `plugin-run-summary.json`-ba is bekerül — a fázis a
záró üzenetébe viszi.

**A pont mappája** (az `out_dir` a pont rögzített tulajdonsága, a projekt gyökeréhez képest):

  a `--round-dir`-es pontok         <round-dir>/plugins/<pont>/<példány>/
    before_validate / validate_scan / after_validate   (a validálás köre: …/validate/round-NN)
    analyze_scan                                       (az analyze iterációja: <ciklus>/analyze/iter-NN)
    implement_check                                    (<ciklus>/test-report/implement; a javító
                                                        önellenőrzése: <kör>/self-check; a
                                                        small-change: test-runs/small-change/<UTC>)
  a 01–08. fázis többi pontja       <ciklus>/plugins/<pont>/<példány>/
  project_setup_sources             specs/project-setup/plugins/<pont>/<példány>/ (ciklus nélkül,
                                    `--cycle-dir` nem kell: a `/as-project-setup` második futása)
  a 09-es pontok                    <ciklus>/test-report/<fázis>/plugins/<pont>/<példány>/
                                    (<fázis>: merge-deploy-test · create-pr · merge)

A kísérletes pontokon (`implement_check`, `before_deploy`, `after_deploy`, a három review-pont és a
hat forrás-pont)
a `<példány>/` előtt egy `attempt-NN/` almappa áll: az első futás `attempt-01/`, a `--attempt <n>`
az `attempt-<n>/`. A review-pontokon (`spec_review`, `plan_code_review`, `plan_test_review`)
előtte még egy `run-NN/`: minden új hívás (kapcsoló nélkül) a következő szabad `run-NN/`-t
nyitja — a fázis minden minőségellenőrzése új futás —, a `--attempt n` és a `--resume` a
legutolsóban fut. A forrás-pontokon (`project_setup_sources`, `cycle_open_sources`, `spec_sources`,
`plan_code_sources`, `plan_test_sources`, `implement_sources`) a kapcsoló nélküli hívás a legutolsó kísérletet kapja (az újrabelépés a rögzített eredményt), a
`--mark-stopped`-dal megállásként zárt kísérlet után a következőt nyitja. A takarítás a példány mappájának `teardown/` almappájába ír. A 09-es pontok
mappája elrejti magát a git elől (`.gitignore` = `*`): a fázis a pont után már nem commitol.

**A következmény** (a pont adja, nem a plugin):

  validate_scan, analyze_scan        FAIL_FIXABLE → exit 1 (a javító hurok; a `validate_scan`
                                     tételei `failure-counter --failed-item: "<példány>: <id>"`
                                     sorokban, a többi ponté `fixable-item: "<példány>: <id>"`)
  validate_scan FAIL_FATAL egy       exit 2 `fatal-ask: "<példány>"` sorokkal: a fázis kérdez —
  `on_fatal: ask` példánytól         újrapróbálás (`--only <példány>`, a többi eredmény marad) ·
                                     folytatás nélküle (`--accept-skip <példány> --reason "<ok>"`:
                                     a példány `SKIPPED`, `user_decision` mezővel, `⚠` sorral) · megállás
  spec_review, plan_code_review,     FAIL_FIXABLE → exit 1 (a fázis javít, `--attempt n --only
  plan_test_review, implement_check  <példány>`-nyal újrafuttat); egy review-pont FAIL_FIXABLE-je
                                     a fázis elfogadott külső review-ja mellett exit 2
  a forrás-pontok (project_setup_,   FAIL_FIXABLE és FAIL_FATAL → exit 1 (a fázis kérdez:
  cycle_open_, spec_, plan_code_,    újrapróbálás `--attempt n --only <példány>`-nyal, legfeljebb 3
  plan_test_, implement_sources)     kísérlet · folytatás forrás nélkül · megállás `--mark-stopped`-dal)
  implement_check FAIL_FATAL         figyelmeztető sor, exit 0 (az ellenőrzés nem futott, a fázis
                                     lezárható); `--strict` mellett (a small-change) exit 2
  a 09-es `after_merge_deploy_test`, `after_create_pr`, `after_merge`
                                     FAIL_* → figyelmeztető sor, exit 0
  minden más pont                    FAIL_* → exit 2 (megállás, ember dönt)
  `--stopped` (a fázis megállás-ága) és a takarítás: FAIL_* → figyelmeztető sor, exit 0

Egy pont egy mappában egyszer fut: a kész pont újrahívása a rögzített eredményt adja (a
kísérletes pontokon kísérletenként; a review-pontokon minden új hívás új `run-NN/`). Kivétel a
megállással (exit 2) zárt pont: az újrahívása — a teendő elvégzése után — újra futtatja; és a
megállás-ágon (`--stopped`) futott pont: a `--stopped` nélküli hívás (a valódi zárás) újra futtatja.

Használat:

  plugin-run.py --point <pont> (--round-dir <kör> | --cycle-dir <ciklus>) [--stopped] [--no-model]
  plugin-run.py --point project_setup_sources   # ciklus nélkül: a `/as-project-setup` forrásai
  plugin-run.py --point <pont> … --resume       # a modell hívása után: a válasz ellenőrzése, tovább
  plugin-run.py --point <pont> … --teardown     # csak a pont takarításai
  plugin-run.py --point <pont> … --attempt <n> --only <példány>   # újrafuttatás: csak a bukott példány
  plugin-run.py --point implement_check … --strict                 # a FAIL_FATAL is megállás
  plugin-run.py --point <forrás-pont> --cycle-dir <ciklus> --mark-stopped   # a forrás-pont megállása
  plugin-run.py --point validate_scan --round-dir <kör> --accept-skip <példány> --reason "<ok>"
                                                # `on_fatal: ask`: folytatás a példány nélkül
  plugin-run.py --preflight [--points <p1,p2>]  # a bekapcsolt `command` példányok `check`-je
  plugin-run.py --check <példány>               # egy példány `check`-je (az `/as-project-setup`)

Kilépő kód: 0 = tovább · 1 = javítható tételek (a fázis vagy a hurok javít) · 2 = megállás
(ember dönt; a hiba megnevezésével) · 3 = a modellnek egy `mcp` / `agent` példányt kell
hívnia, utána `--resume`.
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
from alespec_plugin import in_ci  # noqa: E402

STATE = "plugin-run.json"
VALIDATE_POINTS = ("before_validate", "validate_scan", "after_validate")
# a `--round-dir`-es pontok: a mappájuk `<round-dir>/plugins/<pont>/`
ROUND_POINTS = VALIDATE_POINTS + ("analyze_scan", "implement_check")
# a 09-es pontok: `<ciklus>/test-report/<fázis>/plugins/<pont>/`, a git elől rejtve
PHASE_DIRS = {"before_merge_deploy_test": "merge-deploy-test", "before_deploy": "merge-deploy-test",
              "after_deploy": "merge-deploy-test", "after_merge_deploy_test": "merge-deploy-test",
              "before_create_pr": "create-pr", "after_create_pr": "create-pr",
              "before_merge": "merge", "after_merge": "merge"}
NINE_POINTS = tuple(PHASE_DIRS)
# a review-pontok és a fázisuk (a külső review kivonat-fájljához)
REVIEW_POINTS = {"spec_review": "02", "plan_code_review": "03a", "plan_test_review": "03b"}
# a forrás-pontok (a `00` második futásának javaslatai, az `01` roadmap-blokkja, a `02` / `03a` / `03b`
# vázlata és a `06` első taskja előtt): a kimenetük a dokumentum (a javaslat-tábla, a roadmap-blokk, az
# `implement-log`) forrása; a FAIL_FIXABLE és a FAIL_FATAL is exit 1 — a fázis kérdez (újrapróbálás /
# folytatás forrás nélkül / megállás `--mark-stopped`-dal)
SOURCE_POINTS = ("project_setup_sources", "cycle_open_sources", "spec_sources", "plan_code_sources",
                 "plan_test_sources", "implement_sources")
# a ciklus nélküli pontok: a mappájuk a `specs/project-setup/plugins/<pont>/` (a `00` nyoma, commitolva)
SETUP_POINTS = ("project_setup_sources",)
SETUP_DIR = Path("specs") / "project-setup"
SOURCE_RETRY_LIMIT = 3
# a megismételhető pontok: minden hívás új futás (`run-NN/`) — a `/as-manual-test-plan` a terv minden
# írása után (Tervezett, majd Megvalósult mód) újra szinkronizál
RERUN_POINTS = ("after_manual_test_plan",)
# a kísérletes pontok: `attempt-NN/` almappa (az első futás is)
ATTEMPT_POINTS = tuple(REVIEW_POINTS) + ("implement_check", "before_deploy", "after_deploy") + SOURCE_POINTS \
    + RERUN_POINTS
# a javítható pontok: FAIL_FIXABLE → exit 1; csak itt van `--only`
FIXABLE_POINTS = ("validate_scan", "analyze_scan") + tuple(REVIEW_POINTS) + ("implement_check",) + SOURCE_POINTS
# a 09-es `after` pontok: FAIL_* → figyelmeztetés
WARN_POINTS = ("after_merge_deploy_test", "after_create_pr", "after_merge") + RERUN_POINTS
# a PR körének pontjai a központi CI-ben (a `ci-run-review-merge.sh --preflight` alapja)
CI_POINTS = ("before_validate", "validate_scan", "after_validate", "implement_check", "before_merge",
             "after_merge")
SUBAGENTS = ("low", "medium", "high")
MODEL_TYPES = ("mcp", "agent")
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
    """A ciklus `manual-test-plan.md`-jének gépi adatai a bemenetbe (`manual`: a mód, a környezet
    indító parancsai és a `TG-NN` csoportok lépésekkel); a fájl nélkül üres."""
    f = Path(cycle_dir) / "manual-test-plan.md" if cycle_dir else None
    if not f or not f.is_file():
        return {}
    try:
        import doc_parsers as dp
        return {"manual": dp.manual_test_groups(f.read_text(encoding="utf-8"))}
    except Exception as e:  # noqa: BLE001 — a terv olvasása nem állíthatja meg a pontot
        print(f"⚠ manual-test-plan.md: {e}", file=sys.stderr)
        return {}


def plan_data(cycle_dir):
    """A ciklus `plan.md`-jének gépi adatai a bemenetbe: `scenarios` (a `TS-NN`
    forgatókönyvek mezőkre és lépésekre bontva) és `test_cases` (teszt-függvény →
    `TC-` / `TS-` azonosítók); `plan.md` nélkül (vagy olvashatatlanul) üres."""
    plan_file = Path(cycle_dir) / "plan.md" if cycle_dir else None
    if not plan_file or not plan_file.is_file():
        return {}
    try:
        import doc_parsers as dp
        text = plan_file.read_text(encoding="utf-8")
        return {"scenarios": dp.ts_scenarios(text), "test_cases": dp.plan_test_case_map(text),
                "tc_ts": dp.plan_tc_ts_map(text), "ti_refs": dp.plan_ti_refs(text)}
    except Exception as e:  # noqa: BLE001 — a terv olvasása nem állíthatja meg a pontot
        print(f"⚠ plan.md: {e}", file=sys.stderr)
        return {}


INVENTORY_FIELDS = (("environment", "f_environment"), ("goal", "f_goal"), ("expected", "f_expected_result"),
                    ("run_command", "f_run_command"), ("recipe", "f_recipe"), ("last_run", "f_last_run"),
                    ("source_cycle", "f_source_cycle"), ("source_group", "f_source_group"))


def inventory_data(root):
    """A projekt teszt-leltára (`docs-generated/test-inventory/`) a bemenetbe (`inventory`: a `TI-…`
    tételek mezőkkel, lépésekkel, a futtató parancs fájljaival és teszt-név szelektoraival) — ciklustól
    független, projektszintű tesztesetek; a mappa nélkül üres."""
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
                   "files": sorted(dp.item_paths(it, Path(root))[0]), "selectors": dp.inventory_selectors(it)}
            for key, field in INVENTORY_FIELDS:
                row[key] = (it["fields"].get(fld(field)) or "").strip()
            out.append(row)
        return {"inventory": out}
    except Exception as e:  # noqa: BLE001 — a leltár olvasása nem állíthatja meg a pontot
        print(f"⚠ {INVENTORY_PATH_HINT}: {e}", file=sys.stderr)
        return {}


INVENTORY_PATH_HINT = "docs-generated/test-inventory/"


def resolve(path, root):
    path = Path(path)
    return path if path.is_absolute() else root / path


def find_cycle(start, root):
    """A `--round-dir` legközelebbi `cycle-NN…` nevű őse a projekten belül; None, ha nincs
    (a `small-change` köre)."""
    root = Path(root).resolve()
    for d in [start, *start.parents]:
        if d.resolve() == root:
            return None
        if pl.cycle_token(d.name):
            return d
    return None


def review_run(base, args):
    """A review-pont futás-mappája (`run-NN`): új hívás → a következő szabad, kivéve ha a
    legutolsóban egy hívás még vár; `--resume` és `--attempt n` (n > 1) → a legutolsó."""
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
        for st in sorted((base / f"run-{last:02d}").glob("attempt-*/" + STATE)):
            s = load_state(st.parent)
            if s and not s.get("done"):
                return f"run-{last:02d}"
    return f"run-{(last or 0) + 1:02d}"


def point_dir(args, root):
    """A pont mappája (abszolút), a ciklus mappája (vagy None) és a kör mappája (vagy None);
    hibánál `SystemExit(2)`."""
    point = args.point
    rd = None
    if point in SETUP_POINTS:
        cycle = None
        base = root / SETUP_DIR / "plugins" / point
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
    if point in REVIEW_POINTS or point in RERUN_POINTS:
        base = base / review_run(base, args)
    if point in SOURCE_POINTS and args.attempt is None:
        base = base / f"attempt-{source_attempt(base, args):02d}"
    elif point in ATTEMPT_POINTS:
        base = base / f"attempt-{(args.attempt or 1):02d}"
    return base, cycle, rd


def attempt_numbers(base):
    """A pont mappájában álló `attempt-NN/` kísérletek száma, növekvő sorrendben."""
    nums = []
    if base.is_dir():
        for d in base.iterdir():
            m = re.fullmatch(r"attempt-(\d+)", d.name)
            if m and d.is_dir():
                nums.append(int(m.group(1)))
    return sorted(nums)


def source_attempt(base, args):
    """A forrás-pont kísérlete kapcsoló nélkül: a legutolsó (az újrabelépés a rögzített eredményt
    kapja); ha a legutolsó megállással zárult (`--mark-stopped`), a következő — a pont a fázis
    újraindításakor új kísérletben újra fut."""
    nums = attempt_numbers(base)
    if not nums:
        return 1
    last = nums[-1]
    state = load_state(base / f"attempt-{last:02d}")
    if state and state.get("done") and state.get("exit") == STOP and not args.resume and not args.mark_stopped:
        return last + 1
    return last


def source_retry_line(pdir, point, failed):
    """A forrás-pont bukása után: hányadik kísérlet ez a legutolsó megállás óta, és a következő
    lépés pontos parancsa (vagy hogy a korlát elfogyott)."""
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
    # a ciklus nélküli pont parancsában nincs `--cycle-dir`
    return re.sub(r" --cycle-dir <[^>]+>", "", line) if point in SETUP_POINTS else line


def mark_stopped(args):
    """`--mark-stopped`: a forrás-pont legutolsó kísérlete megállással zárul (`exit 2`) — a fázis
    megállás-ága után (`after_*` `--stopped`) a fázis újraindítása a pontot új kísérletben futtatja."""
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
    """`--accept-skip <példány> --reason "<ok>"`: egy `on_fatal: ask` példány `FAIL_FATAL`-ja után a
    Felhasználó a folytatást választotta — a példány eredménye `SKIPPED` lesz `user_decision` mezővel
    (az eredeti státusz, üzenet és az ok), és a pont következménye újraszámolódik."""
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


# ── egy példány bemenete és futása ──────────────────────────────────────────────

def write_input(inst, action, out_dir, root, point=None, cycle=None, stopped=False):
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
        if stopped:
            data["point"]["stopped"] = True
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


def run_one(inst, action, out_dir, root, point, cycle, stopped=False):
    """Egy `command` példány: (válasz, kimenet)."""
    inp = write_input(inst, action, out_dir, root, point, cycle, stopped)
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
    """Az `--only` egy nem javítható ponton is áll, ha a pont már lefutott, és a nevek közt utólag
    bekötött példány van (a `--check` pótló parancsa), vagy olyan, amelynek a rögzített eredménye
    nem `PASS` (egy hiba utáni újrapróbálás — például a `confluence-docbridge` „publish again” parancsa)."""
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
    """A lefutott pont példányai, amelyek rögzített eredménye nem `PASS` (újrapróbálhatók)."""
    return {r["instance"] for r in (state.get("results") or {}).values() if r.get("status") != "PASS"}


def run_point(args):
    root = pl.project_root()
    pdir, cdir, rdir = point_dir(args, root)
    if args.point in NINE_POINTS:
        # a 09-es fázisok a pont után már nem commitolnak (a merge / a PR megtörtént): a pont
        # mappája elrejti magát a git elől, a fő ágon nem marad commitolatlan fájl
        pdir.mkdir(parents=True, exist_ok=True)
        ignore = cdir / "test-report" / PHASE_DIRS[args.point] / "plugins" / ".gitignore"
        if not ignore.is_file():
            ignore.write_text("*\n", encoding="utf-8")
    state = load_state(pdir)
    if args.resume:
        if not state or not state.get("pending"):
            die(ui("plr_nothing_pending", point=args.point))
    elif state and state.get("done") and not args.stopped and (state.get("exit") == STOP or state.get("stopped")):
        # a megállással zárt pont újrahívása (a teendő elvégzése után), és a megállás-ágon
        # (`--stopped`) futott pont a valódi záráskor újra fut; `--only` mellett (az `on_fatal: ask`
        # újrapróbálása) csak a megnevezett példányok futnak újra, a többi eredménye marad
        print(ui("plr_rerun_after_stop", point=args.point))
        if args.only and not state.get("stopped"):
            state = dict(state, results={k: v for k, v in state["results"].items()
                                         if v["instance"] not in args.only},
                         done=False, pending=None, exit=None)
        else:
            state = None
    elif state and state.get("done") and (set(args.only) - {st["instance"] for st in state.get("order") or []}
                                          or set(args.only) & retry_names(state)):
        # utólag bekötött példány pótlása egy már lefutott ponton: a korábbi eredmények maradnak,
        # csak a `--only` új példányai futnak (lent, a sorrend bővítésével)
        print(ui("plr_catch_up", point=args.point, names=", ".join(args.only)))
    elif state and state.get("done"):
        print(ui("plr_already_done", point=args.point, path=rel(pdir / STATE, root)))
        return report(state, args, root, pdir, cdir)
    elif state and state.get("pending"):
        print(ui("plr_still_pending", point=args.point))
        return ask_model(state, args, root, pdir)
    insts = {i.name: i for i in pl.instances(root)}
    # a bekötés hibái: a pontot is érintő hibás példány FAIL_FATAL, a többi figyelmeztetés
    for i in insts.values():
        for w in i.warnings:
            print(f"⚠ {i.name}: {w}", file=sys.stderr)
    if state and state.get("done") and args.only:
        # egy nem `PASS` eredményű, megnevezett példány újra fut: a régi eredménye kiesik
        again = set(args.only) & retry_names(state)
        if again:
            state = dict(state, results={k: r for k, r in state["results"].items() if r["instance"] not in again})
        more = [st for st in plan(list(insts.values()), args.point, args.teardown, args.only)
                if key(st) not in state["results"] and key(st) not in {key(o) for o in state["order"]}]
        state = dict(state, order=list(state["order"]) + more, done=False, pending=None)
    if not state:
        # a ciklus nélküli pont bemenetében nincs `cycle` (a `/as-project-setup` forrásai)
        cycle = None if args.point in SETUP_POINTS else cycle_info(root, cdir, rdir, args.point, args.target)
        state = {"point": args.point, "stopped": args.stopped, "no_model": args.no_model,
                 "strict": args.strict, "attempt": int(pdir.name.split("-")[1]) if args.point in ATTEMPT_POINTS else None,
                 "cycle": cycle, "order": plan(list(insts.values()), args.point, args.teardown, args.only),
                 "results": {}, "pending": None, "done": False}
    cycle = state["cycle"]
    if args.resume:
        p = state["pending"]
        inst = insts.get(p["instance"])
        out_dir = pdir / p["instance"] / ("teardown" if p["kind"] == "teardown" else "")
        data, problem = pl.check_result(out_dir / pl.RESULT_NAME, out_dir)
        # egy `mcp` válasz, amely tool-hívásra épül (PASS / FAIL_FIXABLE), a nyers válaszokat is
        # elmenti: nélkülük az összefoglaló nem ellenőrizhető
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
            data, _ = run_one(inst, step["kind"], out_dir, root, args.point, cycle, state.get("stopped"))
        elif state["no_model"]:
            data = {"contract": pl.CONTRACT, "status": "SKIPPED", "message": "no model in this context",
                    "items": [], "reports": []}
            pl.write_json(out_dir / pl.RESULT_NAME, data)
        elif inst.code.type in MODEL_TYPES and (inst.config.get("plugin_settings") or {}).get("skip_in_ci") is True \
                and in_ci():
            # a modellel futó példány a CI-ben nem hívható (nincs kit kérdezni, nincs személyes
            # bejelentkezés): `skip_in_ci: true` mellett modellhívás nélkül SKIPPED
            data = {"contract": pl.CONTRACT, "status": "SKIPPED",
                    "message": "skip_in_ci: CI run — the model instance was not called",
                    "items": [], "reports": []}
            pl.write_json(out_dir / pl.RESULT_NAME, data)
        else:
            write_input(inst, step["kind"], out_dir, root, args.point, cycle, state.get("stopped"))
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

def review_accepted(cdir, point, root):
    """A review-pont fázisának külső review-ja elfogadva (a legutolsó kivonat-fájl `Elfogadva`)?
    Szolgáltató-hívás nélkül, a kivonat-fájlokból (az `external-review-check.py` olvasója)."""
    if point not in REVIEW_POINTS or cdir is None:
        return False
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "external_review_check", Path(__file__).resolve().with_name("external-review-check.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _, latest = mod.phase_review(Path(cdir), REVIEW_POINTS[point], root=Path(root))
    except Exception:  # noqa: BLE001 — olvashatatlan kivonat: nincs elfogadott review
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
            # a forrás-pont bukása (FAIL_FIXABLE és FAIL_FATAL is): a fázis kérdez
            fixable = True
            failed_items.append(r["instance"])
            continue
        if r["status"] == "FAIL_FATAL":
            if point in pl.ON_FATAL_POINTS and r.get("on_fatal") == "ask":
                # `on_fatal: ask`: nem megállás — a fázis megkérdezi a Felhasználót
                ask_items.append(r["instance"])
                continue
            if point == "implement_check" and not state.get("strict"):
                # az ellenőrzés el sem indult: a fázis lezárható, a záró üzenet figyelmeztet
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


# ── check és preflight ──────────────────────────────────────────────────────────

def check_one(inst, root):
    """(válasz) — egy `command` példány `action: check`-je egy ideiglenes mappában."""
    tmp = Path(tempfile.mkdtemp(prefix="alespec-check-"))
    data, _ = run_one(inst, "check", tmp, root, None, None)
    return data


SECRET_FILE = "local.env"


def ensure_secret_placeholders(root, inst):
    """A példány titok-nevei (a `plugin_settings` `*_env` kulcsai): ha egy név sem a környezetben,
    sem a `.alespec-secrets/` / `.alespec-env/` egy fájljában nem áll, a `.alespec-secrets/local.env`
    végére egy üres sor kerül (`NÉV=`; a fájl létrejön, ha nincs) — a fejlesztő csak az értéket írja
    be. Értéket soha nem ír és nem ír ki. → [a hozzáadott nevek]."""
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
    """A futó ciklus (a mostani ág ciklusa) már túl van a példány egy ciklus-szintű pontján: a pont
    lefutott (`specs/<ciklus>/plugins/<pont>/plugin-run.json`), és a példány nem volt benne — utólag
    bekötött példány. [(pont, ciklus-mappa)]; a kör-szintű pontok (a validálásé) ismétlődnek, azokra
    nincs mit mondani."""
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
    ap.add_argument("--attempt", type=int, metavar="N", help=ui("plr_h_attempt"))
    ap.add_argument("--strict", action="store_true", help=ui("plr_h_strict"))
    ap.add_argument("--mark-stopped", action="store_true", help=ui("plr_h_mark_stopped"))
    ap.add_argument("--preflight", action="store_true", help=ui("plr_h_preflight"))
    ap.add_argument("--points", help=ui("plr_h_points"))
    ap.add_argument("--check", metavar="INSTANCE", help=ui("plr_h_check"))
    ap.add_argument("--accept-skip", metavar="INSTANCE", help=ui("plr_h_accept_skip"))
    ap.add_argument("--reason", help=ui("plr_h_reason"))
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
            die(ui("plr_point_not_runnable", point=", ".join(unknown), valid=", ".join(pl.POINT_NAMES)))
        return cmd_preflight(pts)
    if not args.point:
        ap.print_help(sys.stderr)
        return STOP
    if args.point not in pl.POINT_NAMES:
        die(ui("pl_point_unknown", point=args.point, where="--point", hint="", valid=", ".join(pl.POINT_NAMES)))
    if args.only and args.point not in FIXABLE_POINTS and not catch_up(args):
        die(ui("plr_only_not_here", point=args.point, valid=", ".join(FIXABLE_POINTS)))
    if args.attempt is not None and (args.point not in ATTEMPT_POINTS or args.attempt < 1):
        die(ui("plr_attempt_not_here", point=args.point, valid=", ".join(ATTEMPT_POINTS)))
    if args.mark_stopped and args.point not in SOURCE_POINTS:
        die(ui("plr_mark_stopped_not_here", point=args.point, valid=", ".join(SOURCE_POINTS)))
    unknown = [n for n in args.only + ([args.accept_skip] if args.accept_skip else [])
               if not (pl.project_root() / pl.PROJECT_DIR / n).is_dir()]
    if unknown:
        die(ui("pl_no_instance", name=", ".join(unknown)))
    if args.mark_stopped:
        return mark_stopped(args)
    if args.accept_skip:
        return accept_skip(args)
    return run_point(args)


if __name__ == "__main__":
    sys.exit(main())
