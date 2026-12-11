#!/usr/bin/env python3
"""A branch-nyitó fázisok git-preflightja — a munkafa állapota egy hívásban, LLM nélkül.

Miért kell: a leágazás előtti ellenőrzés (worktree, HEAD, piszkos fa, push-olatlan
commit, friss fő branch, az eszköz-mappa) öt git-parancs kimenetéből állt össze egy
négyágú döntési fában, leírásból — a modell minden futásban újra levezette. A script
ugyanazt egyszer, gépiesen méri, és megmondja a javasolt lépést a pontos paranccsal;
a modell csak a kimenet szerint ágazik el (a választást kérő kérdés az övé marad).

A script **nem húz** (`git pull`) és nem vált ágat: csak olvas (a `git fetch` frissíti a
távoli-követő ágakat). A húzást a modell futtatja, ha a kimenet ezt javasolja.

Használat:

  git-preflight.py [--json] [--cycle <ciklusmappa | ág>] [--conventions conventions.md]
                   [--main <ág>] [--fetch-timeout 60]

  --cycle   a saját ciklus: a mappa neve (`cycle-07-login`), az útja, vagy egy ágnév
            (`feature/project-setup`). Ennek hiányában a `specs/roadmap.md` folyamatban
            lévő (`✅` nélküli) legutolsó ciklusa.

A kimenet (`--json`):
  {"vcs": "git" | "none", "worktree": "main" | "linked" | null,
   "head": "main" | "own-cycle" | "foreign-cycle" | "detached" | null,
   "branch": str | null, "main_branch": str, "own_cycle": str | null,
   "dirty": [útvonal, …], "install_files": [útvonal, …], "unpushed": int | null, "main_fresh": bool | null,
   "behind": int | null, "tools_present": bool, "fetch_error": str | null,
   "next": a javasolt lépés kulcsa, "message": a javaslat a pontos paranccsal}

  `install_files`: csak a beállítás hívásában (`--cycle …project-setup…`) — a telepítő saját,
  commitolatlan fájljai (`install_files.py`); ezek nem piszkos fa: a beállítás ágára mennek,
  és ott a `setup-branch.py` commitolja őket.

  next: `no-vcs` (minden git-lépés kimarad) · `dirty` (kérdezd meg: commit vagy
  folytatás) · `tools-missing` (`worktree-setup.py`) · `foreign-cycle` (a soros /
  párhuzamos választás) · `push-first` (push-olatlan commit a fő ágon) · `pull` (a fő
  branch nem friss) · `branch` (mehet a leágazás) · `resume` (a saját ciklus ága) ·
  `detached` (leválasztott HEAD idegen helyen)

Kilépő kódok: 0 = a kimenet megvan (a döntés a `next` mezőben) · 2 = használati hiba
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from lang_keys import commands, doc, fld, ui  # noqa: E402

HERE = Path(__file__).resolve().parent
# A ciklusazonosító (`cycle-12`, `cycle-12.1`) a `cycle_ids` közös olvasójával.
import install_files  # noqa: E402
from cycle_ids import fmt as _id_fmt, parse as _id_parse, to_id as _to_id  # noqa: E402
ROADMAP_HEAD_RE = re.compile(r"^#{2,4}\s+(?:cycle|ciklus)[\s-]*0*(\d+(?:\.\d+)?)(?![\d.]\d)(.*)$",
                             re.IGNORECASE | re.MULTILINE)


def git(args, cwd=None, timeout=None):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        return subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout, env=env)
    except FileNotFoundError:
        return None
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 124, "", "timeout")


def out(args, cwd=None):
    r = git(args, cwd)
    return r.stdout.strip() if r is not None and r.returncode == 0 else None


def conv_field(conventions, key):
    try:
        text = Path(conventions).read_text(encoding="utf-8")
    except OSError:
        return None
    rx = re.compile(r"^\s*[-*]?\s*\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.+)$")
    for line in text.splitlines():
        m = rx.match(line)
        if m:
            return m.group(1).strip()
    return None


def is_no_vcs(conventions):
    value = conv_field(conventions, "f_vcs")
    if not value:
        return False
    value = value.strip("_*`\"„” ").lower()
    return value.startswith("nincs") or value.startswith("no ") or value == "no"


def main_name(explicit, conventions):
    if explicit:
        return explicit
    value = conv_field(conventions, "f_main_branch")
    if value:
        m = re.match(r"[\w./-]+", value.strip("`").strip())
        if m:
            return m.group(0)
    return "main"


def own_cycle(explicit, root):
    """A saját ciklus azonosítója: a `--cycle` értéke, vagy a roadmap legutolsó, `✅`
    nélküli ciklusa (`cycle-NN`)."""
    if explicit:
        value = explicit.rstrip("/")
        return Path(value).name if value.startswith("specs/") else value
    roadmap = root / "specs" / "roadmap.md"
    try:
        text = roadmap.read_text(encoding="utf-8")
    except OSError:
        return None
    open_nums = [_to_id(m.group(1)) for m in ROADMAP_HEAD_RE.finditer(text) if "✅" not in m.group(2)]
    return f"cycle-{_id_fmt(max(open_nums))}" if open_nums else None


def is_own(branch, cycle):
    if not branch or not cycle:
        return False
    if branch == cycle or branch.endswith("/" + cycle):
        return True
    # a pontos azonosító (`cycle_ids`): a `cycle-12` nem a `cycle-12.1_…` ág ciklusa, és fordítva
    m, b = _id_parse(cycle), _id_parse(branch.rsplit("/", 1)[-1]) or _id_parse(branch)
    return bool(m and b and m == b)


def scripts_rel():
    """Az eszköz-mappa útja a saját tárolója gyökeréhez képest (pl. `.claude/scripts`)."""
    top = out(["rev-parse", "--show-toplevel"], HERE)
    if not top:
        return None
    try:
        return HERE.relative_to(Path(top).resolve())
    except ValueError:
        return None


def measure(args):
    res = {"vcs": "git", "worktree": None, "head": None, "branch": None, "main_branch": None,
           "own_cycle": None, "dirty": [], "install_files": [], "unpushed": None, "main_fresh": None, "behind": None,
           "tools_present": True, "fetch_error": None, "next": None, "message": None}
    top = out(["rev-parse", "--show-toplevel"])
    conventions = Path(args.conventions) if args.conventions else (Path(top) if top else Path(".")) / "conventions.md"
    if not top or is_no_vcs(conventions):
        res.update(vcs="none", next="no-vcs", message=ui("gp_no_vcs"))
        return res
    root = Path(top)
    main = main_name(args.main, conventions)
    res["main_branch"] = main
    common = out(["rev-parse", "--git-common-dir"], root) or ".git"
    git_dir = out(["rev-parse", "--git-dir"], root) or ".git"
    common_path = Path(common) if Path(common).is_absolute() else root / common
    dir_path = Path(git_dir) if Path(git_dir).is_absolute() else root / git_dir
    linked = common_path.resolve() != dir_path.resolve()
    res["worktree"] = "linked" if linked else "main"
    rel = scripts_rel()
    # csak ha a script ugyanennek a tárolónak egy worktree-jéből fut (a közös git-mappa egyezik)
    own_common = out(["rev-parse", "--path-format=absolute", "--git-common-dir"], HERE)
    same_repo = own_common is not None and Path(own_common).resolve() == common_path.resolve()
    if linked and rel is not None and same_repo:
        res["tools_present"] = (root / rel).is_dir()
    branch = out(["symbolic-ref", "--quiet", "--short", "HEAD"], root)
    res["branch"] = branch
    cycle = own_cycle(args.cycle, root)
    res["own_cycle"] = cycle
    if not branch:
        res["head"] = "detached"
    elif branch == main:
        res["head"] = "main"
    elif is_own(branch, cycle):
        res["head"] = "own-cycle"
    else:
        res["head"] = "foreign-cycle"
    status = out(["status", "--porcelain"], root) or ""
    res["dirty"] = [line[3:] for line in status.splitlines() if line.strip()]
    if args.cycle and "project-setup" in args.cycle and res["dirty"]:
        res["install_files"], res["dirty"] = install_files.split_dirty(root)
    remotes = (out(["remote"], root) or "").split()
    if "origin" in remotes:
        r = git(["fetch", "--quiet", "origin", main], root, timeout=args.fetch_timeout)
        if r is None or r.returncode != 0:
            lines = ((r.stderr if r is not None else "") or "").strip().splitlines()
            res["fetch_error"] = lines[-1] if lines else "git fetch"
        ref = f"origin/{main}" if out(["rev-parse", "--verify", "--quiet", f"origin/{main}"], root) else None
        if ref:
            behind = out(["rev-list", "--count", f"HEAD..{ref}"], root)
            res["behind"] = int(behind) if behind and behind.isdigit() else None
            if res["head"] in ("main", "detached"):
                res["main_fresh"] = res["behind"] == 0 if res["fetch_error"] is None else None
        unpushed = out(["rev-list", "--count", "HEAD", "--not", "--remotes"], root)
        res["unpushed"] = int(unpushed) if unpushed and unpushed.isdigit() else None
    decide(res, root)
    return res


def decide(res, root):
    """A javasolt lépés és az üzenet — mindig javaslattal és a pontos paranccsal."""
    cmd_setup = commands(f"python3 {(scripts_rel() or Path('<platform-scripts-mappa>')).as_posix()}/worktree-setup.py .")
    if res["dirty"]:
        res["next"], res["message"] = "dirty", ui("gp_dirty", n=len(res["dirty"]),
                                                 v1=", ".join(res["dirty"][:8]))
    elif res["worktree"] == "linked" and not res["tools_present"]:
        res["next"], res["message"] = "tools-missing", ui("gp_tools_missing", cmd=cmd_setup)
    elif res["head"] == "foreign-cycle":
        res["next"], res["message"] = "foreign-cycle", ui("gp_foreign", branch=res["branch"],
                                                         main=res["main_branch"])
    elif res["head"] == "own-cycle":
        res["next"], res["message"] = "resume", ui("gp_resume", branch=res["branch"])
    elif res["head"] == "main" and res["unpushed"]:
        res["next"], res["message"] = "push-first", ui("gp_push_first", n=res["unpushed"],
                                                      main=res["main_branch"])
    elif res["head"] == "main" and res["main_fresh"] is False:
        res["next"], res["message"] = "pull", ui("gp_pull", n=res["behind"], main=res["main_branch"],
                                                 cmd=commands(f"python3 {(scripts_rel() or Path('<platform-scripts-mappa>')).as_posix()}/git-preflight.py --pull"))
    elif res["head"] == "main":
        msg = ui("gp_branch_ready", main=res["main_branch"])
        if res["install_files"]:
            msg += " " + ui("gp_install_carry", n=len(res["install_files"]))
        if res["fetch_error"]:
            msg += " " + ui("gp_fetch_failed", error=res["fetch_error"])
        res["next"], res["message"] = "branch", msg
    elif res["head"] == "detached" and res["worktree"] == "linked" and res["main_fresh"]:
        res["next"], res["message"] = "branch", ui("gp_branch_ready_linked", main=res["main_branch"])
    else:
        res["next"], res["message"] = "detached", ui("gp_detached", main=res["main_branch"])


def pull():
    """`--pull`: `git pull --ff-only` of the current branch, guarding the local secret files — a pull that
    brings in a commit which took such a file out of tracking would delete the developer's own copy; it is
    written back. Without a remote there is nothing to pull."""
    from secrets_env import local_files, restore_local_files
    top = out(["rev-parse", "--show-toplevel"]) or "."
    if not out(["remote"]):
        print(ui("gp_pull_no_remote"))
        return 0
    before = local_files(top)
    r = subprocess.run(["git", "pull", "--ff-only"], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", cwd=top)
    restored = restore_local_files(top, before)
    if restored:
        print(ui("gp_secrets_restored", files=", ".join(restored)))
    if r.returncode != 0:
        print(ui("gp_pull_failed", err=(r.stderr or r.stdout).strip()[-400:]), file=sys.stderr)
        return 1
    print(ui("gp_pulled", head=out(["log", "-1", "--format=%h %s"], top) or "?"))
    return 0


def main():
    ap = argparse.ArgumentParser(description=doc(__doc__.splitlines()[0], "gp_doc"))
    ap.add_argument("--json", action="store_true", help=ui("gp_h_json"))
    ap.add_argument("--cycle", help=ui("gp_h_cycle"))
    ap.add_argument("--conventions", help=ui("gp_h_conventions"))
    ap.add_argument("--main", help=ui("gp_h_main"))
    ap.add_argument("--fetch-timeout", type=int, default=60)
    ap.add_argument("--pull", action="store_true", help=ui("gp_h_pull"))
    args = ap.parse_args()
    if args.pull:
        return pull()
    res = measure(args)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    print(ui("gp_summary", vcs=res["vcs"], worktree=res["worktree"] or "—", head=res["head"] or "—",
             branch=res["branch"] or "—", dirty=len(res["dirty"]),
             unpushed="—" if res["unpushed"] is None else res["unpushed"],
             fresh="—" if res["main_fresh"] is None else ui("gp_yes" if res["main_fresh"] else "gp_no")))
    print(f"→ {res['next']}: {res['message']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
