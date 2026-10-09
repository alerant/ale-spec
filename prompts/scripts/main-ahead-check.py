#!/usr/bin/env python3
"""Előrébb jár-e a fő branch a ciklus ágánál — a közös `context-check` blokk
hívja minden fázis-skill elején, LLM nélkül.

Miért kell: ha a fő branch a ciklus futása közben előrement (egy másik ciklus
beolvadt), a ciklus terve és kódja a régi alapon készül tovább, és a különbség
csak a ciklusvégen, a fő branch behozásakor derül ki. A script ezt a fázis
belépőjénél jelzi, és kiírja a szinkronizálás kimásolható parancsát.

Használat:

  main-ahead-check.py --skill <a skill neve> [--cycle specs/<ciklus>]
                      [--conventions conventions.md] [--main <ág>] [--ci]

  --skill   a hívó skill neve (`as-write-spec`, `as-05-analyze`, `05-analyze`
            egyaránt jó: az `as-` előtag és a fázisszám elhagyható). A
            kivételeket a script ebből ismeri (lásd `EXEMPT`, `WARN_ONLY`).
  --cycle   a ciklus mappája a kiírt parancshoz; ha hiányzik, a script az ág
            nevéből keresi meg a `specs/cycle-*` mappák közül.
  --main    a fő branch neve (alap: a `conventions.md` `Fő branch` mezője,
            különben `main`, majd `master`).
  --ci      CI-futás (a fő branch épp előtte jött be) — ugyanez, ha az
            `AS_CI_RUN` env var be van állítva (a `ci-run-skill.sh` állítja),
            vagy a futtató szabványos CI env varjai közül valamelyik.

Menete: `git fetch origin <fő branch>`, majd `git log HEAD..origin/<fő branch>`.
Remote nélkül a helyi fő branch-csel vet össze (párhuzamos ciklusok
worktree-ben).

Felfüggesztés-mód (az `as-synchronize-cycle` A ága hívja, a jelölő törlése előtt):

  main-ahead-check.py --suspension specs/<ciklus> [--main <ág>]

  A ciklus `suspended.md`-jéből kiolvassa a hibajavító ciklust (a `Hibajavító
  ciklus` mező, régi jelölőben a `Miért` sor `cycle-…` neve), és megnézi, hogy a fő
  branch `specs/roadmap.md`-jében a címsora `✅`-tel lezárt-e (a `09b` a beolvasztás
  előtt, a ciklus ágán zárja le — a `main`-re a beolvasztással kerül). Remote nélkül
  és No-VCS projektben a helyi fő branch, illetve a munkafa roadmapja számít.
    0 = a hibajavító ciklus a fő branch-en lezárva — a felfüggesztés feloldható
    1 = még nincs lezárva a fő branch-en — STOP, előbb a beolvasztása
    3 = nem dönthető el (nincs `suspended.md`, nincs benne ciklusnév, nincs roadmap)

Kilépő kódok:
  0 = nem jár előrébb · kivételes skill · CI-futás · No-VCS · a fő branch
      nem található · a `fetch` nem sikerült (figyelmeztetéssel) · az
      `as-cycle-status` (ott csak figyelmeztet)
  1 = a fő branch előrébb jár: a kimenet a tény, a commitok és a parancs
  2 = használati hiba
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from lang_keys import fld, load_keys  # noqa: E402

# A kivételek a skill normalizált nevével (`as-` és a fázisszám nélkül):
EXEMPT = {
    "synchronize-cycle",                    # ő oldja fel
    "merge", "merge-deploy-test",           # a ciklusvég maga hozza be
    "project-setup", "add-cycles",           # a branch-nyitó preflight méri
    "brainstorm", "report-bug", "export-doc", "run-tests",  # cikluson kívül
}
WARN_ONLY = {"cycle-status"}                # nem áll meg, csak kijelzi

CI_ENV = ("AS_CI_RUN", "GITHUB_ACTIONS", "TF_BUILD", "GITLAB_CI", "JENKINS_URL",
          "BUILDKITE", "CIRCLECI")


def ui(key, **kw):
    text = load_keys().get("ui", {}).get(key)
    if text is None:
        raise SystemExit(f"main-ahead-check: hiányzó ui kulcs: {key} — telepítsd újra a projektet")
    return text.format(**kw) if kw else text


def normalize(skill):
    s = skill.strip().lstrip("/").lower()
    s = re.sub(r"^as-", "", s)
    return re.sub(r"^\d{2}[a-z]?-", "", s)


def git(args, cwd=None, timeout=None):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        return subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout, env=env)
    except FileNotFoundError:
        return None
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 124, "", "timeout")


def out(args, cwd):
    r = git(args, cwd)
    return r.stdout.strip() if r is not None and r.returncode == 0 else None


def field(conventions, key):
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
    value = field(conventions, "f_vcs")
    if not value:
        return False
    value = value.strip("_*`\"„” ").lower()
    return value.startswith("nincs") or value.startswith("no ") or value == "no"


def main_name(explicit, conventions):
    if explicit:
        return explicit
    value = field(conventions, "f_main_branch")
    if value:
        m = re.match(r"[\w./-]+", value.strip("`").strip())
        if m:
            return m.group(0)
    return None


def in_ci(flag):
    if flag:
        return True
    if any(os.environ.get(k) for k in CI_ENV):
        return True
    return os.environ.get("CI", "").lower() in ("true", "1", "yes")


def resolve_cycle(explicit, root, branch):
    if explicit:
        p = Path(explicit)
        try:
            p = p.resolve().relative_to(root)
        except ValueError:
            pass
        return p.as_posix().rstrip("/")
    specs = root / "specs"
    if branch and specs.is_dir():
        hits = [d.name for d in specs.iterdir()
                if d.is_dir() and d.name.startswith("cycle-") and d.name in branch]
        if len(hits) == 1:
            return f"specs/{hits[0]}"
        if hits:   # a leghosszabb illeszkedés (cycle-1 vs. cycle-12-…)
            return f"specs/{max(hits, key=len)}"
    return "specs/" + ui("mac_cycle_placeholder")


def bugfix_cycle_of(cycle_dir):
    """A felfüggesztett ciklus `suspended.md`-jéből a hibajavító ciklus neve, vagy None."""
    try:
        text = (Path(cycle_dir) / "suspended.md").read_text(encoding="utf-8")
    except OSError:
        return None
    names = [fld("f_bugfix_cycle"), "Hibajavító ciklus", "Bugfix cycle"]
    rx = re.compile(r"^\s*\*\*(?:" + "|".join(re.escape(n) for n in names) + r"):\*\*(.*)$", re.MULTILINE)
    m = rx.search(text)
    pool = [m.group(1)] if m else []
    pool.append(text)          # régi jelölő: a `Miért` sor neve
    for chunk in pool:
        hit = re.search(r"\b(cycle-\d+[\w.-]*)", chunk)
        if hit:
            return hit.group(1).rstrip(".-")
    return None


def roadmap_closed(roadmap_text, cycle_name):
    """A roadmapban a ciklus címsora `✅`-tel lezárt-e (None: nincs ilyen címsor)."""
    num = re.match(r"cycle-0*(\d+)", cycle_name)
    if not num:
        return None
    pat = re.compile(rf"cycle[-\s]*0*{num.group(1)}\b", re.IGNORECASE)
    for line in roadmap_text.splitlines():
        if line.lstrip().startswith("#") and pat.search(line):
            return "✅" in line or re.search(r"\((?:kész|done|lezárva|closed)\)", line, re.IGNORECASE) is not None
    return None


def main_ref(root, name, fetch_timeout):
    """A fő branch hivatkozása (`origin/<név>` vagy a helyi név), vagy None."""
    has_origin = out(["remote"], root)
    has_origin = bool(has_origin) and "origin" in has_origin.split()
    candidates = [name] if name else ["main", "master"]
    if has_origin:
        for cand in candidates:
            r = git(["fetch", "--quiet", "origin", cand], root, timeout=fetch_timeout)
            if r is not None and r.returncode == 0:
                return f"origin/{cand}"
    for cand in candidates:
        if out(["rev-parse", "--verify", "--quiet", f"{cand}^{{commit}}"], root):
            return cand
    return None


def check_suspension(args):
    cycle = Path(args.suspension)
    if not (cycle / "suspended.md").is_file():
        print(ui("mac_susp_none", cycle=cycle.as_posix()))
        return 3
    fix = bugfix_cycle_of(cycle)
    if not fix:
        print(ui("mac_susp_unknown"))
        return 3
    top = out(["rev-parse", "--show-toplevel"], None)
    text, where = None, None
    if top:
        root = Path(top)
        conventions = Path(args.conventions) if args.conventions else root / "conventions.md"
        if not is_no_vcs(conventions):
            ref = main_ref(root, main_name(args.main, conventions), args.fetch_timeout)
            if ref:
                text, where = out(["show", f"{ref}:specs/roadmap.md"], root), ref
    if text is None and Path("specs/roadmap.md").is_file():
        text, where = Path("specs/roadmap.md").read_text(encoding="utf-8"), "specs/roadmap.md"
    state = roadmap_closed(text or "", fix)
    if state is None:
        print(ui("mac_susp_no_roadmap", fix=fix, where=where or "specs/roadmap.md"))
        return 3
    if state:
        print(ui("mac_susp_landed", fix=fix, where=where))
        return 0
    print(ui("mac_susp_pending", fix=fix, where=where))
    return 1


def main():
    ap = argparse.ArgumentParser(description="Előrébb jár-e a fő branch a ciklus ágánál.")
    ap.add_argument("--skill", help="a hívó skill neve")
    ap.add_argument("--suspension", help="felfüggesztés-mód: a felfüggesztett ciklus mappája")
    ap.add_argument("--cycle", help="a ciklus mappája (a kiírt parancshoz)")
    ap.add_argument("--conventions", help="a conventions.md útja (alap: a repó gyökerében)")
    ap.add_argument("--main", help="a fő branch neve")
    ap.add_argument("--ci", action="store_true", help="CI-futás: nincs ellenőrzés")
    ap.add_argument("--fetch-timeout", type=int, default=60)
    args = ap.parse_args()
    if args.suspension:
        return check_suspension(args)
    if not args.skill:
        print("HIBA: a --skill (vagy a --suspension) kötelező", file=sys.stderr)
        return 2

    skill = normalize(args.skill)
    if not skill:
        print("HIBA: üres --skill", file=sys.stderr)
        return 2
    if skill in EXEMPT:
        print(ui("mac_exempt", skill=args.skill))
        return 0
    if in_ci(args.ci):
        print(ui("mac_ci"))
        return 0

    top = out(["rev-parse", "--show-toplevel"], None)
    if not top:
        print(ui("mac_no_vcs"))
        return 0
    root = Path(top)
    conventions = Path(args.conventions) if args.conventions else root / "conventions.md"
    if is_no_vcs(conventions):
        print(ui("mac_no_vcs"))
        return 0

    name = main_name(args.main, conventions)
    branch = out(["rev-parse", "--abbrev-ref", "HEAD"], root)
    has_origin = out(["remote"], root)
    has_origin = bool(has_origin) and "origin" in has_origin.split()

    candidates = [name] if name else ["main", "master"]
    ref = None
    if has_origin:
        for cand in candidates:
            r = git(["fetch", "--quiet", "origin", cand], root, timeout=args.fetch_timeout)
            if r is None:
                print(ui("mac_no_vcs"))
                return 0
            if r.returncode != 0:
                if "couldn't find remote ref" in r.stderr:
                    continue   # ez a név nincs a remote-on — a következő jelölt
                err = (r.stderr.strip().splitlines() or ["?"])[-1]
                print(ui("mac_fetch_failed", error=err))
                return 0
            ref = f"origin/{cand}"
            break
    if ref is None:
        for cand in candidates:
            if out(["rev-parse", "--verify", "--quiet", f"{cand}^{{commit}}"], root):
                ref = cand
                break
    if ref is None:
        print(ui("mac_no_main", main=" / ".join(candidates)))
        return 0
    main_short = ref.split("/", 1)[1] if ref.startswith("origin/") else ref
    if branch == main_short:
        print(ui("mac_on_main", main=main_short))
        return 0

    count = out(["rev-list", "--count", f"HEAD..{ref}"], root)
    n = int(count) if count and count.isdigit() else 0
    if n == 0:
        print(ui("mac_ok", main=ref))
        return 0

    cycle = resolve_cycle(args.cycle, root, branch)
    log = out(["log", "--oneline", "-5", f"HEAD..{ref}"], root) or ""
    warn_only = skill in WARN_ONLY
    lines = [("⚠ " if warn_only else "⛔ ") + ui("mac_ahead", main=ref, n=n)]
    lines += [f"  - {l}" for l in log.splitlines()]
    if n > 5:
        lines.append(f"  - … (+{n - 5})")
    lines += ["", ui("mac_recommend"), "", f"    /as-synchronize-cycle input: @{cycle}", ""]
    lines.append(ui("mac_warn_only") if warn_only else ui("mac_offer"))
    print("\n".join(lines))
    return 0 if warn_only else 1


if __name__ == "__main__":
    sys.exit(main())
