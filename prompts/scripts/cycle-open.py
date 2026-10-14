#!/usr/bin/env python3
"""Ciklusszám és ágnyitás — egy hívásban, LLM nélkül.

Miért kell: a következő ciklusszámot és az ágnevet a modell számolta leírásból (a helyi
és a távoli ágak, a `specs/` mappa és a `roadmap.md` maximuma + 1, majd `git switch -c`
a konvenció szerinti névvel). Egy elnézett távoli ág két ciklusnak ugyanazt a számot adta,
egy rosszul behelyettesített ágnév pedig a ciklusvégen bukott el. A script ugyanazt egy
helyen, gépiesen végzi.

Használat:

  cycle-open.py --next [--json]
  cycle-open.py --create <név> [--flow quick-flow] [--bugfix-for MM] [--jira <kulcs>]
                [--dry-run] [--json]
  cycle-open.py --create <slug> --flow small-change [--jira <kulcs>] [--dry-run] [--json]
  cycle-open.py --list-open [--json]

  --next        a következő szabad ciklusszám, mellékhatás nélkül: a helyi ágak, a
                távoliak (`git ls-remote --heads origin`; hálózati hibánál figyelmeztetés,
                és a távoli-követő ágakból számol), a `specs/` mappa és a `roadmap.md`
                címsorai közül a legnagyobb + 1. No-VCS projektben csak a két utóbbi.
  --create      a mappanév és az ágnév a konvenció szerint, és az ág megnyitása
                (`git switch -c`). A név kebab-case. A mappanév:
                  teljes flow             cycle-NN-<név>
                  --flow quick-flow       cycle-NN_quick-flow_<név>
                  --bugfix-for MM         cycle-KK_bugfix-for-MM_<név>
                  mindkettő               cycle-KK_quick-flow_bugfix-for-MM_<név>
                Egy MEGLÉVŐ ciklusmappa nevével (`--create cycle-03-login`) a script nem
                számol: csak az ágat nyitja meg hozzá. Ha a munkafa már a ciklus ágán
                áll, az folytatás (nincs ágváltás). No-VCS projektben csak a szám és a
                mappa (`vcs: none`).
  --flow small-change  az apró út (`as-small-change`) rövid ága: ciklusszám és ciklusmappa
                NÉLKÜL; az ágnév-sablon `cycle-NN-<name>` helyére `small-change-<slug>` kerül
                (alapból `feature/small-change-<slug>`; külön álló helyőrzőknél a `cycle-NN`
                helyére `small-change`, a `<name>` helyére a slug). No-VCS projektben
                `exit 2` (az apró útnak ág és commit kell).
  --list-open   a nyitott ciklus-ágak, mellékhatás nélkül: a helyi és a távoli-követő
                ágak közül a `cycle-NN` mintájúak, amelyek nincsenek beolvasztva a fő ágba
                (`conventions.md` fő-ág mezője; `git for-each-ref --no-merged`), és a ciklus
                mappája sem áll a fő ágon (a squash-beolvasztás után megmaradt ág nem
                nyitott). Mindegyikhez az ág, a ciklus mappája (az ág fájáról) és hogy
                felfüggesztett-e (`suspended.md` az ág mappájában). No-VCS projektben üres
                lista. A hívója az `as-report-bug`: a fő ágon állva is megtalálja a futó
                ciklust.
  --jira        a jegyszám, ha a `conventions.md` ágnév-sablonjában `<jira>` áll.
  --dry-run     csak kiszámolja és kiírja; nem hoz létre semmit.

Az ágnév-sablon a `conventions.md` git-szekciójának ágnév-mezője, helyőrzőkkel:
`cycle-NN` (a ciklus azonosítója), `<name>` (a név), `<jira>` (a jegyszám); alapból
`feature/cycle-NN-<name>`. A `cycle-NN-<name>` együtt a teljes mappanévre cserélődik.
Nem sablon-alakú mező (régi projekt) → `exit 2`, a `/as-project-setup frissítés`
javaslatával.

Kilépő kódok: 0 = rendben (a kimenet a szám, a mappa, az ág) · 1 = a git-lépés bukott
(a kimenet az okkal és a javasolt lépéssel) · 2 = használati hiba (rossz név, nem
sablon-alakú ágnév-szabály, hiányzó `--jira`, túl hosszú ágnév)
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from lang_keys import doc, fld, ui  # noqa: E402

CYCLE_NUM_RE = re.compile(r"cycle-0*(\d+)")
ROADMAP_HEAD_RE = re.compile(r"^#{2,4}\s+.*?\b(?:cycle|ciklus)[\s-]*0*(\d+)\b", re.IGNORECASE | re.MULTILINE)
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
EXISTING_RE = re.compile(r"^cycle-\d+[-_]")
DEFAULT_TEMPLATE = "feature/cycle-NN-<name>"
MAX_BRANCH_BYTES = 244


def git(args, cwd=None, timeout=None):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        return subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout, env=env)
    except FileNotFoundError:
        return None
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 124, "", "timeout")


def out(args, cwd=None, timeout=None):
    r = git(args, cwd, timeout)
    return r.stdout if r is not None and r.returncode == 0 else None


def conv_text(path):
    try:
        return Path(path).read_text(encoding="utf-8")
    except OSError:
        return ""


def conv_field(text, key):
    # a mezőnév után egy zárójeles jegyzet is állhat (`Branch-elnevezési stratégia (BD8)`)
    rx = re.compile(r"^\s*[-*]?\s*\*\*" + re.escape(fld(key)) + r"(?:\s*\([^)*]*\))?:\*\*[ \t]*(.*)$",
                    re.MULTILINE)
    m = rx.search(text)
    return m.group(1).strip() if m else None


def is_no_vcs(text):
    value = conv_field(text, "f_vcs")
    if not value:
        return False
    value = value.strip("_*`\"„” ").lower()
    return value.startswith("nincs") or value.startswith("no ") or value == "no"


def branch_template(text):
    """(sablon | None, nyers érték). A sablon az első backtickes szakasz, vagy az érték
    első szava; `cycle-NN` nélkül nem sablon-alakú."""
    raw = conv_field(text, "f_branch_naming")
    if raw is None or not raw.strip() or raw.strip().startswith("_"):
        return DEFAULT_TEMPLATE, raw
    tick = re.search(r"`([^`]+)`", raw)
    cand = (tick.group(1) if tick else raw.split()[0]).strip()
    return (cand if "cycle-NN" in cand else None), raw


def numbers_from(names):
    return {int(m.group(1)) for n in names for m in [CYCLE_NUM_RE.search(n)] if m}


def scan(root, vcs, fetch_timeout):
    """{forrás: {számok}}, figyelmeztetések."""
    found, warnings = {}, []
    specs = root / "specs"
    if specs.is_dir():
        found["specs"] = numbers_from(d.name for d in specs.iterdir() if d.is_dir())
    roadmap = specs / "roadmap.md"
    if roadmap.is_file():
        found["roadmap"] = {int(m.group(1)) for m in
                            ROADMAP_HEAD_RE.finditer(roadmap.read_text(encoding="utf-8"))}
    if vcs:
        local = out(["for-each-ref", "--format=%(refname:short)", "refs/heads/"], root) or ""
        found["local"] = numbers_from(local.split())
        remotes = (out(["remote"], root) or "").split()
        if "origin" in remotes:
            r = git(["ls-remote", "--heads", "origin"], root, timeout=fetch_timeout)
            if r is not None and r.returncode == 0:
                found["remote"] = numbers_from(line.split("refs/heads/", 1)[-1]
                                               for line in r.stdout.splitlines())
            else:
                err = ((r.stderr if r is not None else "") or "").strip().splitlines()
                warnings.append(ui("co_remote_failed", error=err[-1] if err else "git ls-remote"))
                tracking = out(["for-each-ref", "--format=%(refname:short)", "refs/remotes/"], root) or ""
                found["remote-tracking"] = numbers_from(tracking.split())
    return found, warnings


def next_number(found):
    nums = set().union(*found.values()) if found else set()
    return (max(nums) if nums else 0) + 1


def folder_name(num, name, flow, bugfix_for):
    nn = f"{num:02d}"
    if bugfix_for is not None:
        mm = f"{int(bugfix_for):02d}"
        tag = f"_quick-flow_bugfix-for-{mm}_" if flow == "quick-flow" else f"_bugfix-for-{mm}_"
        return f"cycle-{nn}{tag}{name}"
    if flow == "quick-flow":
        return f"cycle-{nn}_quick-flow_{name}"
    return f"cycle-{nn}-{name}"


def split_folder(folder):
    """(a ciklus-azonosító a flow- és a bugfix-taggel, a név): a sablon `cycle-NN` és
    `<name>` helyőrzője ezekre cserélődik, ha nem együtt állnak."""
    m = re.match(r"^(cycle-\d+(?:_quick-flow)?(?:_bugfix-for-\d+)?)[-_](.+)$", folder)
    return (m.group(1), m.group(2)) if m else (folder, "")


def branch_name(template, folder, jira):
    ident, name = split_folder(folder)
    b = template.replace("cycle-NN-<name>", folder)
    b = b.replace("cycle-NN", ident).replace("<name>", name)
    if "<jira>" in b:
        b = b.replace("<jira>", jira or "")
    return b


def main_branch(text):
    value = conv_field(text, "f_main_branch") or ""
    tick = re.search(r"`([^`]+)`", value)
    cand = (tick.group(1) if tick else (value.split() or [""])[0]).strip()
    return cand if cand and not cand.startswith("_") else "main"


def list_open(root, text, vcs):
    """A fő ágba be nem olvasztott ciklus-ágak: [{branch, ref, remote_only, folder, suspended}]."""
    main = main_branch(text)
    if not vcs:
        return main, []
    base = next((ref for ref in (f"refs/heads/{main}", f"refs/remotes/origin/{main}")
                 if out(["rev-parse", "--verify", "--quiet", ref], root)), None)
    if base is None:
        return main, []
    refs = (out(["for-each-ref", "--no-merged", base, "--format=%(refname)",
                 "refs/heads/", "refs/remotes/origin/"], root) or "").split()
    main_specs = set((out(["ls-tree", "-d", "--name-only", base, "specs/"], root) or "").split())
    found = {}
    for ref in refs:
        if ref.startswith("refs/heads/"):
            name, remote = ref[len("refs/heads/"):], False
        else:
            name, remote = ref[len("refs/remotes/origin/"):], True
        if name == "HEAD" or not CYCLE_NUM_RE.search(name) or (remote and name in found):
            continue
        dirs = (out(["ls-tree", "-d", "--name-only", ref, "specs/"], root) or "").split()
        cycle_dirs = [d for d in dirs if d.split("/", 1)[-1] in name.replace("/", " ").split()
                      or d.split("/", 1)[-1] == name.rsplit("/", 1)[-1]]
        if not cycle_dirs:
            num = CYCLE_NUM_RE.search(name).group(1)
            cycle_dirs = [d for d in dirs if (m := CYCLE_NUM_RE.search(d)) and m.group(1) == num]
        folder = cycle_dirs[0] if cycle_dirs else None
        if folder and folder in main_specs:
            continue                      # a mappa a fő ágon áll: beolvasztva (squash)
        suspended = bool(folder) and git(["cat-file", "-e", f"{ref}:{folder}/suspended.md"], root).returncode == 0
        found[name] = {"branch": name, "ref": ref, "remote_only": remote, "folder": folder,
                       "suspended": suspended}
    return main, sorted(found.values(), key=lambda x: x["branch"])


def emit(args, data, lines):
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print("\n".join(lines))


def fail(args, code, message, data=None):
    payload = dict(data or {}, error=message)
    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(message, file=sys.stderr)
    return code


def open_small_change(args, root, text, vcs):
    """Az apró út rövid ága: nincs ciklusszám és ciklusmappa; az ág a fő branch-ről,
    a munkafa (az apró változás) változatlanul átjön rá."""
    slug = args.create.strip().strip("/")
    if not NAME_RE.match(slug):
        return fail(args, 2, ui("co_bad_name", name=slug))
    if args.bugfix_for is not None:
        return fail(args, 2, ui("co_small_change_bugfix"))
    data = {"vcs": "git" if vcs else "none", "number": None, "folder": None, "branch": None,
            "created_branch": False, "resumed": False, "existing_folder": False,
            "dry_run": args.dry_run, "warnings": []}
    if not vcs:
        return fail(args, 2, ui("co_small_change_no_vcs"), data)
    template, raw = branch_template(text)
    if template is None:
        return fail(args, 2, ui("co_not_template", v1=fld("f_branch_naming"), raw=raw or "—"), data)
    if "<jira>" in template and not args.jira:
        return fail(args, 2, ui("co_jira_required", v1=fld("f_branch_naming"), template=template), data)
    branch = template.replace("cycle-NN-<name>", f"small-change-{slug}")
    branch = branch.replace("cycle-NN", "small-change").replace("<name>", slug)
    if "<jira>" in branch:
        branch = branch.replace("<jira>", args.jira or "")
    data["branch"] = branch
    if len(branch.encode("utf-8")) > MAX_BRANCH_BYTES:
        return fail(args, 2, ui("co_too_long", n=len(branch.encode("utf-8")), max=MAX_BRANCH_BYTES), data)
    if git(["check-ref-format", "--branch", branch], root).returncode != 0:
        return fail(args, 2, ui("co_bad_branch", branch=branch), data)
    current = (out(["symbolic-ref", "--quiet", "--short", "HEAD"], root) or "").strip()
    if current == branch:
        data["resumed"] = True
        emit(args, data, [ui("co_small_change_resume", branch=branch)])
        return 0
    if args.dry_run:
        emit(args, data, [ui("co_small_change_dry_run", branch=branch)])
        return 0
    if out(["rev-parse", "--verify", "--quiet", f"refs/heads/{branch}"], root):
        return fail(args, 1, ui("co_small_change_exists", branch=branch), data)
    r = git(["switch", "-c", branch], root)
    if r is None or r.returncode != 0:
        err = ((r.stderr if r is not None else "") or "").strip()
        return fail(args, 1, ui("co_switch_failed", branch=branch, error=err[-300:] or "git switch"), data)
    data["created_branch"] = True
    emit(args, data, [ui("co_small_change_created", branch=branch)])
    return 0


def main():
    ap = argparse.ArgumentParser(description=doc(__doc__.splitlines()[0], "co_doc"))
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--next", action="store_true", help=ui("co_h_next"))
    mode.add_argument("--create", metavar=ui("co_metavar_name"), help=ui("co_h_create"))
    mode.add_argument("--list-open", action="store_true", help=ui("co_h_list_open"))
    ap.add_argument("--flow", choices=("quick-flow", "small-change"), help=ui("co_h_flow"))
    ap.add_argument("--bugfix-for", metavar="MM", help=ui("co_h_bugfix_for"))
    ap.add_argument("--jira", help=ui("co_h_jira"))
    ap.add_argument("--conventions", default=None, help=ui("co_h_conventions"))
    ap.add_argument("--dry-run", action="store_true", help=ui("co_h_dry_run"))
    ap.add_argument("--json", action="store_true", help=ui("co_h_json"))
    ap.add_argument("--fetch-timeout", type=int, default=60)
    args = ap.parse_args()

    top = out(["rev-parse", "--show-toplevel"])
    root = Path(top.strip()) if top else Path.cwd()
    text = conv_text(args.conventions or root / "conventions.md")
    vcs = bool(top) and not is_no_vcs(text)

    if args.next:
        found, warnings = scan(root, vcs, args.fetch_timeout)
        num = next_number(found)
        data = {"vcs": "git" if vcs else "none", "next": num, "next_id": f"cycle-{num:02d}",
                "sources": {k: sorted(v) for k, v in found.items()}, "warnings": warnings}
        emit(args, data, warnings + [ui("co_next", n=f"{num:02d}",
                                        v1=", ".join(f"{k}: {max(v) if v else '—'}" for k, v in found.items()) or "—")])
        return 0

    if args.list_open:
        main, items = list_open(root, text, vcs)
        data = {"vcs": "git" if vcs else "none", "main": main, "open": items}
        lines = ([ui("co_open_head", main=main)] + [
            ui("co_open_item", branch=i["branch"], folder=i["folder"] or "—",
               remote=ui("co_open_remote") if i["remote_only"] else "",
               suspended=ui("co_open_suspended") if i["suspended"] else "") for i in items]
                 if items else [ui("co_open_none", main=main)])
        emit(args, data, lines)
        return 0

    if args.flow == "small-change":
        return open_small_change(args, root, text, vcs)

    name = args.create.strip().strip("/")
    if name.startswith("specs/"):
        name = name[len("specs/"):]
    existing = bool(EXISTING_RE.match(name)) and (root / "specs" / name).is_dir()
    warnings = []
    if existing:
        folder, num = name, int(CYCLE_NUM_RE.search(name).group(1))
    else:
        if not NAME_RE.match(name):
            return fail(args, 2, ui("co_bad_name", name=name))
        if args.bugfix_for is not None and not str(args.bugfix_for).isdigit():
            return fail(args, 2, ui("co_bad_bugfix_for", v1=args.bugfix_for))
        found, warnings = scan(root, vcs, args.fetch_timeout)
        num = next_number(found)
        folder = folder_name(num, name, args.flow, args.bugfix_for)
    data = {"vcs": "git" if vcs else "none", "number": num, "folder": f"specs/{folder}",
            "branch": None, "created_branch": False, "resumed": False, "existing_folder": existing,
            "dry_run": args.dry_run, "warnings": warnings}

    if not vcs:
        if not args.dry_run:
            (root / "specs" / folder).mkdir(parents=True, exist_ok=True)
        emit(args, data, warnings + [ui("co_no_vcs", folder=f"specs/{folder}")])
        return 0

    template, raw = branch_template(text)
    if template is None:
        return fail(args, 2, ui("co_not_template", v1=fld("f_branch_naming"), raw=raw or "—"), data)
    if "<jira>" in template and not args.jira:
        return fail(args, 2, ui("co_jira_required", v1=fld("f_branch_naming"), template=template), data)
    branch = branch_name(template, folder, args.jira)
    data["branch"] = branch
    if len(branch.encode("utf-8")) > MAX_BRANCH_BYTES:
        return fail(args, 2, ui("co_too_long", n=len(branch.encode("utf-8")), max=MAX_BRANCH_BYTES), data)
    if git(["check-ref-format", "--branch", branch], root).returncode != 0:
        return fail(args, 2, ui("co_bad_branch", branch=branch), data)

    current = (out(["symbolic-ref", "--quiet", "--short", "HEAD"], root) or "").strip()
    if current == branch:
        data["resumed"] = True
        if not args.dry_run:
            (root / "specs" / folder).mkdir(parents=True, exist_ok=True)
        emit(args, data, warnings + [ui("co_resume", branch=branch, folder=f"specs/{folder}")])
        return 0
    if args.dry_run:
        emit(args, data, warnings + [ui("co_dry_run", branch=branch, folder=f"specs/{folder}")])
        return 0
    exists = out(["rev-parse", "--verify", "--quiet", f"refs/heads/{branch}"], root)
    r = git(["switch", branch] if exists else ["switch", "-c", branch], root)
    if r is None or r.returncode != 0:
        err = ((r.stderr if r is not None else "") or "").strip()
        return fail(args, 1, ui("co_switch_failed", branch=branch, error=err[-300:] or "git switch"), data)
    data["created_branch"] = not exists
    data["resumed"] = bool(exists)
    (root / "specs" / folder).mkdir(parents=True, exist_ok=True)
    emit(args, data, warnings + [ui("co_created" if not exists else "co_switched",
                                     branch=branch, folder=f"specs/{folder}")])
    return 0


if __name__ == "__main__":
    sys.exit(main())
