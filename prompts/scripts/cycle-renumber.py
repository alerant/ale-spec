#!/usr/bin/env python3
"""Egy nem hibajavító ciklus a futó ciklus elé — az átszámozás egy hívásban, LLM nélkül.

Miért kell: a futó ciklus elé szúrt, sürgős (nem hiba jellegű) ciklus a futó ciklus számát veszi
át (`cycle-NN_priority[_quick-flow]_<név>`); a futó és minden nem lezárt ciklus `NN`-től felfelé
eggyel hátrébb tolódik. Egy `12.1` elé nincs szabad alsorszám — ezért átszámozás, nem alsorszám.
Az eltolás több ágat érint (a futó ciklus ága, a párhuzamos tervezési ablak ágai, a roadmap
tervezett szakaszai), és a ciklus száma a commit-üzenetekben kulcs: ezt kézzel nem lehet
biztonságosan végigvinni.

Használat (a projekt gyökeréből, a `/as-add-cycle-before-current` hívja):

  cycle-renumber.py --insert <név> [--flow quick-flow] [--running NN] [--dry-run] [--json]

A menet:

  1. a futó ciklus: a `06`–`09` sávban álló aktív nyitott ciklus (`cycle-open.py --list-open`;
     a sávot a commitok mutatják: a fő ág óta a `specs/`-en kívüli fájlt érintő commit — egy
     tervezési ág kódot nem commitol —, vagy `07-validate` / `08-doc-sync` tárgyú commit). Ha a
     sáv üres: a `HEAD` ágának aktív ciklusa; a fő ágon állva az egyetlen aktív ciklus; különben
     `exit 1`, a jelöltekkel (a `--running NN` választ). Megáll (`exit 1`, változás nélkül): a
     munkafa nem tiszta; a futó ciklus alsorszámos; egy nyitott hibajavító ciklus áll előtte (egy
     `NN-1.M` még nem olvadt be — előbb azt kell lezárni); a futó ciklus a ciklusvégen tart (van
     `08-doc-sync` commitja); egy eltolódó ciklus mappájában nem követett, nem a keret futási
     termékei közé tartozó fájl áll; egy eltolódó ciklusnak nyitott külső review-ja van (a
     eredményfájl `Várakozik` / `Változtatást kér` állapotú — az ág átnevezése a PR célját
     törölné); `--flow quick-flow` mellett még nincs `docs-generated/system-overview.md` (a
     projekt első ciklusa csak teljes lehet — a `cycle-open.py` őre, az átszámozás ELŐTT);
  2. az eltolás: minden nyitott ciklus-ág, amelynek egész száma `NN` vagy nagyobb (a futó, a
     tervezési ablak ágai, egy felfüggesztett), a legnagyobbtól lefelé, a SAJÁT ágán: a
     roadmap felzárkóztatása a napló rajta még nem szereplő soraival, majd az eltolás
     (`roadmap_ids.shift_roadmap`: a nem lezárt címsorok és a rájuk mutató hivatkozások — az
     ág nélküli tervezett szakaszok is), a teljes napló (`specs/renumber-log.md`), `git mv` a
     mappára, a mappa ciklus-hivatkozásai (`suspended.md`, `cycle-design-input.md` mezői), a
     mappa dokumentumainak címsora (`# Cycle 07: …` → `# Cycle 08: …`), a
     futó ciklusnál a `suspended.md` (`Előrevett ciklus` mezővel), egy commit
     (`cycle-<új>: renumber (cycle-<régi> → cycle-<új>)`), és `git branch -m`. Egy csak távoli
     ág helyi követő ágat kap (`git switch`); egy másik munkafában kivett ág ott dolgozódik fel
     (a munkafa mappájának neve a régi számot viseli — `git worktree move`, a felhasználóval);
  3. az új ciklus: vissza a fő ágra, a roadmapot és a naplót a futó ciklus ágáról veszi át, és a
     `cycle-open.py --create <név> --priority --before NN [--flow quick-flow]` nyitja az ágát
     (a roadmap-szakasz helye: `roadmap_insert_before`; a szakaszt a skill írja).

Push nincs: a pusholt ágak listáját (`pushed`) és a parancsokat a kimenet adja, a skill egy
jóváhagyással futtatja őket (`git push -u origin <új ág>`, `git push origin --delete <régi
ág>`). Amíg a régi távoli ág áll, a `cycle-open.py --list-open` a naplóban átnevezettként
kihagyja. No-VCS projektben csak a mappák, a roadmap és a napló (a futó ciklus: az egyetlen nem
lezárt, nem felfüggesztett mappa, vagy a `--running NN`).

A `--dry-run` a tervet írja ki (a futó ciklus, régi → új mappa és ág, a napló sora), változás
nélkül; a `--json` gépi alakban (`running`, `shifts`, `new_folder`, `log_row`, `pushed`,
`worktrees`, `opened`).

A futó ciklus dokumentumai (`--check-running`, `--dry-run`, `--json`: `running.docs`): teljes
flow-ban a `spec.md`, a `plan.md` és a `tasks.md`, quick-flow-ban a `spec-plan.md` és a `tasks.md`,
a státuszukkal — vagy *„még nincs — nem akadály”*. A futó ciklus bármely fázisban állhat
(`01`–`08`): a beékelés feltételei között a fázisa nem szerepel, a hiányzó terv nem akadály; a
kimenet ezt egy sorban ki is mondja (a skill az összevetéshez csak a meglévő dokumentumokat
használja). A munkafából olvas, ha a futó ciklus ága van kivéve (vagy verziókezelés nélkül),
különben a futó ciklus ágáról.

Kilépő kódok: 0 = kész (vagy `--dry-run`) · 1 = megállás változás nélkül (a kimenet a teendővel),
vagy az új ág nyitása bukott az átszámozás után (a kimenet megmondja, mi kész) · 2 = használati
hiba.
"""
import argparse
import datetime
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lang_keys import doc, fld, ui  # noqa: E402
import cycle_ids  # noqa: E402
from cycle_ids import fmt, ident, parse, to_id  # noqa: E402
from roadmap_ids import REF_RE, _renumber_refs, replay_log, roadmap_segments, shift_roadmap  # noqa: E402,F401


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CO = _load("_cycle_open", "cycle-open.py")


def git(args, cwd):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", env=env, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return None


def out(args, cwd):
    r = git(args, cwd)
    return r.stdout if r is not None and r.returncode == 0 else None


def must(args, cwd):
    r = git(args, cwd)
    if r is None or r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {((r.stderr if r else '') or '').strip()[-300:]}")
    return r.stdout


# ── a futó ciklus ──────────────────────────────────────────────────────────────
BAND_SUBJECT_RE = r":\s*(?:07-validate|08-doc-sync)\b"


def in_band(root, main, item):
    """A ciklus a `06`–`09` sávban áll-e: a fő ág óta a `specs/`-en kívüli fájlt érintő commit (a
    megvalósítás; tervezési ág kódot nem commitol), vagy `07-validate` / `08-doc-sync` commit."""
    rng = f"{main}..{item['ref']}"
    files = (out(["log", "--no-merges", "--format=", "--name-only", rng], root) or "").split()
    if any(f and not f.startswith("specs/") for f in files):
        return True
    subjects = (out(["log", "--no-merges", "--format=%s", rng], root) or "").splitlines()
    return any(re.search(BAND_SUBJECT_RE, s) for s in subjects)


def at_cycle_end(root, main, item):
    subjects = (out(["log", "--no-merges", "--format=%s", f"{main}..{item['ref']}"], root) or "").splitlines()
    return any(re.search(r":\s*08-doc-sync\b", s) for s in subjects)


def find_running(root, main, items, forced):
    """(a futó ciklus sora | None, a jelöltek) — lásd a docstring 1. pontját."""
    active = [i for i in items if not i["suspended"] and to_id(i["id"])]
    if forced is not None:
        hit = [i for i in active if to_id(i["id"]) == forced]
        return (hit[0] if len(hit) == 1 else None), active
    band = [i for i in active if in_band(root, main, i)]
    if len(band) == 1:
        return band[0], band
    if len(band) > 1:
        return None, band
    current = (out(["symbolic-ref", "--quiet", "--short", "HEAD"], root) or "").strip()
    here = [i for i in active if i["branch"] == current]
    if here:
        return here[0], here
    if current == main and len(active) == 1:
        return active[0], active
    return None, active


# ── a napló ────────────────────────────────────────────────────────────────────
def render_log(rows):
    head = [f"# {ui('crn_log_title')}", "", ui("crn_log_intro"), "", ui("crn_log_header"), "|---|---|---|---|---|---|"]
    body = [r["line"] for r in sorted(rows, key=lambda r: r["n"])]
    return "\n".join(head + body) + "\n"


def log_line(n, date, inserted, threshold, folders, branches):
    pairs = lambda xs: "; ".join(f"`{a}` → `{b}`" for a, b in xs) or "—"
    return f"| {n} | {date} | `{inserted}` | `{fmt(threshold)}` | {pairs(folders)} | {pairs(branches)} |"


# ── a mappa hivatkozásai ───────────────────────────────────────────────────────
REF_FIELDS = ("f_bugfix_cycle", "f_priority_cycle", "f_suspended_cycle")


def shift_refs_in(path, mapping):
    """A mappa ciklus-hivatkozó mezőinek (`Hibajavító ciklus`, `Előrevett ciklus`,
    `Felfüggesztett ciklus`) eltolása; True, ha változott."""
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return False
    names = {fld(k) for k in REF_FIELDS} | {"Hibajavító ciklus", "Bugfix cycle", "Előrevett ciklus",
                                              "Priority cycle", "Felfüggesztett ciklus", "Suspended cycle"}
    rx = re.compile(r"^\s*\*\*(?:" + "|".join(re.escape(n) for n in names) + r"):\*\*")
    lines = text.splitlines(keepends=True)
    new = [_renumber_refs(l, mapping) if rx.match(l) else l for l in lines]
    if new != lines:
        path.write_text("".join(new), encoding="utf-8")
        return True
    return False


def runtime_only(root, folder):
    """A mappa nem követett / gitignore-olt fájljai közül azok, amelyek NEM a keret futási termékei."""
    text = out(["status", "--porcelain", "--untracked-files=all", "--ignored", "--", f"specs/{folder}"], root) or ""
    bad = []
    for line in text.splitlines():
        if line[:2] not in ("??", "!!"):
            continue
        path = line[3:].strip().strip('"')
        if not CO.runtime_product(f"specs/{folder}", path, root):
            bad.append(path)
    return bad


# ── a fő menet ─────────────────────────────────────────────────────────────────
STATUS_RX = None


def running_docs(root, running, vcs):
    """The running cycle's documents: [{"doc", "status"}] — `status` None: not there yet, which is never an
    obstacle (the running cycle may stand in any phase). From the working tree when the running cycle's branch is
    checked out (or without VCS), otherwise from its branch."""
    global STATUS_RX
    folder = running.get("folder")
    if not folder:
        return []
    if STATUS_RX is None:
        STATUS_RX = re.compile(r"\*\*" + re.escape(fld("f_status")) + r":\*\*[ \t]*(.+)")
    names = ("spec-plan.md", "tasks.md") if cycle_ids.is_quick_flow(folder.split("/")[-1]) \
        else ("spec.md", "plan.md", "tasks.md")
    head = (out(["symbolic-ref", "--quiet", "--short", "HEAD"], root) or "").strip() if vcs else None
    here = not vcs or head == running.get("branch")
    docs = []
    for name in names:
        if here:
            p = Path(root, folder, name)
            try:
                text = p.read_text(encoding="utf-8") if p.is_file() else None
            except OSError:
                text = None
        else:
            text = out(["show", f"{running.get('ref') or running.get('branch')}:{folder}/{name}"], root)
        status = None
        if text is not None:
            m = STATUS_RX.search("\n".join(text.splitlines()[:25]))
            status = re.sub(r"\s+", " ", m.group(1).replace("`", "")).strip() if m else "?"
        docs.append({"doc": name, "status": status})
    return docs


def docs_lines(data):
    """The printed lines of `running.docs`: one per document, then the sentence that the phase is no obstacle."""
    docs = (data.get("running") or {}).get("docs") or []
    if not docs:
        return []
    return ([ui("crn_docs_head")]
            + [ui("crn_doc_row", doc=d["doc"], status=d["status"]) if d["status"] is not None
               else ui("crn_doc_missing", doc=d["doc"]) for d in docs]
            + [ui("crn_any_phase")])


def emit(args, data, lines, code=0):
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print("\n".join(lines))
    return code


def stop(args, data, message):
    data = dict(data, stopped=message)
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(message)
    return 1


def worktrees(root):
    """{ág: munkafa útja} a többi munkafára (a mostanit kihagyva)."""
    here = Path(root).resolve()
    res, path = {}, None
    for line in (out(["worktree", "list", "--porcelain"], root) or "").splitlines():
        if line.startswith("worktree "):
            path = line[len("worktree "):].strip()
        elif line.startswith("branch refs/heads/") and path and Path(path).resolve() != here:
            res[line[len("branch refs/heads/"):].strip()] = path
    return res


OPEN_REVIEW_STATES = ("er_waiting", "er_changes_requested")


def open_reviews(root, items):
    """The open external reviews (PR / MR) of the cycles that would move: renaming the cycle branch deletes
    the target of the PR, and the review branch and the result file keep the old name. The result file
    (`<spec|plan>-pr-result-<N>.md`, in the cycle's folder) is read from the cycle branch and from its review
    branches (`<branch>--review-<phase>`, local and remote) — `/as-external-review-create` commits it on the
    review branch."""
    erc = _load("_external_review_check", "external-review-check.py")
    found = []
    for i in items:
        if not i["folder"] or not i["branch"]:
            continue
        refs = [i["ref"]] if i["ref"] else []
        listed = out(["for-each-ref", "--format=%(refname)", f"refs/heads/{i['branch']}--review-*",
                      f"refs/remotes/origin/{i['branch']}--review-*"], root) or ""
        refs += [r for r in listed.split() if r]
        seen = set()
        for ref in refs:
            names = (out(["ls-tree", "--name-only", ref, "--", f"{i['folder']}/"], root) or "").split()
            for n in names:
                p = Path(n)
                if not erc.EXTRACT_RE.match(p.name):
                    continue
                try:
                    x = erc.read_extract(p, text=out(["show", f"{ref}:{n}"], root) or "", shown=f"{ref}:{n}")
                except Exception:  # noqa: BLE001 — a malformed result file is the review gate's job
                    continue
                if x["status"] in OPEN_REVIEW_STATES and x["pr"] not in seen:
                    seen.add(x["pr"])
                    found.append(f"`{i['folder']}` — PR #{x['pr']} ({x['url'] or '—'})")
    return found


TITLE_RE = re.compile(r"^#\s")


def shift_titles_in(folder, old, new):
    """The title line (the first `# ` heading) of the top-level documents of the moved cycle's folder:
    `# Cycle 07: name` → `# Cycle 08: name` (only the cycle's own number); True, if something changed."""
    changed = False
    for f in sorted(Path(folder).glob("*.md")):
        try:
            lines = f.read_text(encoding="utf-8").split("\n")
        except OSError:
            continue
        for k, line in enumerate(lines[:12]):
            if TITLE_RE.match(line):
                new_line = _renumber_refs(line, {old: new})
                if new_line != line:
                    lines[k] = new_line
                    f.write_text("\n".join(lines), encoding="utf-8")
                    changed = True
                break
    return changed


def plan(root, text, vcs, args):
    """A terv: (data, megállás szövege | None)."""
    main = CO.main_branch(text)
    data = {"vcs": "git" if vcs else "none", "main": main, "dry_run": args.dry_run}
    forced = to_id(args.running) if args.running else None
    if args.running and forced is None:
        return data, ui("crn_bad_running", v=args.running)
    if vcs:
        _main, items = CO.list_open(root, text, vcs)
        running, cands = find_running(root, main, items, forced)
        if running is None:
            names = ", ".join(f"`{i['branch']}`" for i in cands) or "—"
            return data, ui("crn_no_running" if not cands else "crn_many_running", names=names)
    else:
        rtext = CO.read_roadmap(root)[1] or ""
        closed = {s["num"] for s in roadmap_segments(rtext)[1] if s["kind"] == "cycle" and "✅" in s["title"]}
        items = []
        for d in sorted((root / "specs").glob("cycle-*")):
            cid = parse(d.name)
            if d.is_dir() and cid and cid not in closed:
                items.append({"branch": None, "ref": None, "remote_only": False, "folder": f"specs/{d.name}",
                              "id": fmt(cid), "suspended": (d / "suspended.md").is_file(), "bugfix": cycle_ids.is_bugfix(d.name)})
        active = [i for i in items if not i["suspended"]]
        running = next((i for i in active if to_id(i["id"]) == forced), None) if forced else \
            (active[0] if len(active) == 1 else None)
        if running is None:
            return data, ui("crn_no_running_novcs", names=", ".join(f"`{i['folder']}`" for i in active) or "—")
    rid = to_id(running["id"])
    data["running"] = {"folder": running["folder"], "branch": running["branch"], "id": fmt(rid)}
    data["running"]["docs"] = running_docs(root, running, vcs)
    # the project's first cycle is always a full one — checked here, before anything moves
    if args.flow == "quick-flow":
        if CO.first_cycle_block(Path(root), argparse.Namespace(flow="quick-flow", bugfix=None)):
            return data, ui("crn_first_cycle_full", path=CO.SYSTEM_OVERVIEW, name=args.insert)
    if len(rid) > 1:
        return data, ui("crn_running_sub", folder=running["folder"])
    if vcs:
        dirty = out(["status", "--porcelain", "--untracked-files=no"], root)
        if dirty is None:
            return data, ui("crn_dirty", files="?")
        if dirty.strip():
            if not args.dry_run:
                return data, ui("crn_dirty", files=", ".join(l[3:] for l in dirty.splitlines()[:8]))
        if args.dry_run:
            # a próba és a belépő (`--check-running`) nem áll meg a nem commitolt munkán: megnevezi — a skill
            # ugyanabban a kérdésben felajánlja a commitot (PE1), az éles futás előtt
            loose = out(["status", "--porcelain", "--untracked-files=all"], root) or ""
            data["uncommitted"] = [l[3:].strip().strip('"') for l in loose.splitlines() if l.strip()]
        if at_cycle_end(root, main, running):
            return data, ui("crn_cycle_end", folder=running["folder"])
    fixes = [i for i in items if i["bugfix"] and to_id(i["id"]) and len(to_id(i["id"])) > 1
             and to_id(i["id"])[0] < rid[0]]
    if fixes:
        return data, ui("crn_open_bugfix", names=", ".join(f"`{(i['folder'] or i['branch'])}`" for i in fixes))
    threshold = (rid[0],)
    shifted = sorted([i for i in items if to_id(i["id"]) and len(to_id(i["id"])) == 1
                      and to_id(i["id"])[0] >= rid[0]], key=lambda i: to_id(i["id"]), reverse=True)
    if vcs:
        reviews = open_reviews(root, shifted)
        if reviews:
            return data, ui("crn_open_review", reviews="; ".join(reviews))
        for i in shifted:
            if i["folder"] and Path(root, i["folder"]).is_dir() and i["branch"] == running["branch"]:
                bad = runtime_only(root, i["folder"].split("/", 1)[-1])
                if bad and not args.dry_run:
                    return data, ui("crn_untracked", folder=i["folder"], files=", ".join(bad[:8]))
    wts = worktrees(root) if vcs else {}
    shifts = []
    for i in shifted:
        old_f = (i["folder"] or "").split("/", 1)[-1] or None
        new_id = (to_id(i["id"])[0] + 1,)
        shifts.append({"from_folder": old_f, "to_folder": cycle_ids.with_id(old_f, new_id) if old_f else None,
                       "from_branch": i["branch"], "ref": i["ref"],
                       "to_branch": cycle_ids.with_id(i["branch"], new_id) if i["branch"] else None,
                       "from_id": i["id"], "to_id": fmt(new_id), "remote_only": i["remote_only"],
                       "worktree": wts.get(i["branch"]), "running": i is running})
    quick = args.flow == "quick-flow"
    data.update({"threshold": fmt(threshold), "shifts": shifts,
                 "new_folder": f"specs/{cycle_ids.folder(threshold, args.insert, quick, priority=True)}"})
    return data, None


def run_log_text(root, vcs, data):
    """A futó ciklus ágának naplója (a leghosszabb az eltolódó ágak közül)."""
    if not vcs:
        return cycle_ids.read_log(root)
    best = ""
    for s in data["shifts"]:
        t = out(["show", f"{s['ref']}:{cycle_ids.LOG_REL}"], root) or ""
        if len(cycle_ids.parse_log(t)) > len(cycle_ids.parse_log(best)):
            best = t
    return best


def apply_on_tree(cwd, s, rows_full, new_row, mapping, running_marker, vcs=True, roadmap=True):
    """Egy ág (vagy No-VCS-ben a munkafa) átszámozása a `cwd` munkafában: a roadmap és a napló
    (`roadmap`), a mappa és a hivatkozásai."""
    rm = Path(cwd) / "specs" / "roadmap.md"
    if roadmap and rm.is_file():
        text = rm.read_text(encoding="utf-8")
        have = {r["n"] for r in cycle_ids.parse_log(cycle_ids.read_log(cwd))}
        own = [to_id(s["from_id"])[0]] if s.get("from_id") and have != {r["n"] for r in rows_full} else []
        text = replay_log(text, [r for r in rows_full if r["n"] not in have], keep=own)
        rm.write_text(shift_roadmap(text, new_row["threshold"]), encoding="utf-8")
    if roadmap:
        (Path(cwd) / cycle_ids.LOG_REL).parent.mkdir(parents=True, exist_ok=True)
        (Path(cwd) / cycle_ids.LOG_REL).write_text(render_log(rows_full + [new_row]), encoding="utf-8")
    old_dir = Path(cwd) / "specs" / (s["from_folder"] or "")
    new_dir = Path(cwd) / "specs" / (s["to_folder"] or "")
    if s["from_folder"] and old_dir.is_dir():
        if vcs:
            must(["mv", f"specs/{s['from_folder']}", f"specs/{s['to_folder']}"], cwd)
        else:
            old_dir.rename(new_dir)
        for name in ("suspended.md", "cycle-design-input.md"):
            shift_refs_in(new_dir / name, mapping)
        shift_titles_in(new_dir, to_id(s["from_id"])[0], to_id(s["to_id"])[0])
        if running_marker:
            (new_dir / "suspended.md").write_text(running_marker, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=doc(__doc__.splitlines()[0], "crn_doc"))
    ap.add_argument("--insert", metavar=ui("co_metavar_name"), help=ui("crn_h_insert"))
    ap.add_argument("--check-running", action="store_true", help=ui("crn_h_check_running"))
    ap.add_argument("--flow", choices=("quick-flow",), help=ui("crn_h_flow"))
    ap.add_argument("--running", metavar="NN", help=ui("crn_h_running"))
    ap.add_argument("--conventions", default=None, help=ui("co_h_conventions"))
    ap.add_argument("--dry-run", action="store_true", help=ui("co_h_dry_run"))
    ap.add_argument("--json", action="store_true", help=ui("co_h_json"))
    args = ap.parse_args()
    if args.check_running:
        # csak a futó ciklus keresése, mellékhatás nélkül — a skill a belépőjén, az interjú előtt hívja
        args.insert, args.dry_run = "check-running", True
    elif not args.insert:
        ap.error("--insert")
    if not CO.NAME_RE.match(args.insert):
        print(ui("co_bad_name", name=args.insert), file=sys.stderr)
        return 2

    top = out(["rev-parse", "--show-toplevel"], None)
    root = Path(top.strip()) if top else Path.cwd()
    conv = Path(args.conventions) if args.conventions else root / "conventions.md"
    text = CO.conv_text(conv)
    vcs = bool(top) and not CO.is_no_vcs(text)

    data, why = plan(root, text, vcs, args)
    if why:
        return stop(args, data, why)
    warn = [ui("crn_uncommitted", files=", ".join(data["uncommitted"][:12])
               + (" …" if len(data["uncommitted"]) > 12 else ""))] if data.get("uncommitted") else []
    if args.check_running:
        print("\n".join([ui("crn_check_running_ok", folder=data["running"]["folder"])] + docs_lines(data) + warn))
        return 0
    threshold = to_id(data["threshold"])
    rows = cycle_ids.parse_log(run_log_text(root, vcs, data))
    inserted = data["new_folder"].split("/", 1)[-1]
    today = datetime.date.today().isoformat()
    n = max([r["n"] for r in rows], default=0) + 1
    folders = [(s["from_folder"], s["to_folder"]) for s in data["shifts"] if s["from_folder"]]
    branches = [(s["from_branch"], s["to_branch"]) for s in data["shifts"] if s["from_branch"]]
    line = log_line(n, today, inserted, threshold, folders, branches)
    new_row = cycle_ids.parse_log(line)[0]
    data["log_row"] = line
    mapping = {to_id(s["from_id"])[0]: to_id(s["to_id"])[0] for s in data["shifts"]}
    marker = "# {t}\n\n**{f}:** `{c}`\n".format(t=ui("crn_suspended_title"), f=fld("f_priority_cycle"), c=inserted)
    lines = [ui("crn_running", folder=data["running"]["folder"], branch=data["running"]["branch"] or "—",
                threshold=data["threshold"])]
    for s in data["shifts"]:
        lines.append(ui("crn_shift", f=s["from_folder"] or "—", t=s["to_folder"] or "—",
                        b=f" · `{s['from_branch']}` → `{s['to_branch']}`" if s["from_branch"] else ""))
    lines.append(ui("crn_new", folder=data["new_folder"]))
    if args.dry_run:
        return emit(args, data, [ui("crn_dry")] + lines + docs_lines(data) + warn)

    pushed, wt_notes = [], []
    if not vcs:
        # No-VCS-ben egy munkafa van: a roadmap és a napló egyszer tolódik, a mappák egyenként
        apply_on_tree(root, {"from_folder": None}, rows, new_row, mapping, None, vcs=False)
        for s in data["shifts"]:
            apply_on_tree(root, s, rows, new_row, mapping, marker if s["running"] else None,
                          vcs=False, roadmap=False)
    else:
        main = data["main"]
        start = (out(["symbolic-ref", "--quiet", "--short", "HEAD"], root) or "").strip()
        try:
            for s in data["shifts"]:
                cwd = s["worktree"] or root
                if not s["worktree"]:
                    current = (out(["symbolic-ref", "--quiet", "--short", "HEAD"], root) or "").strip()
                    if current != s["from_branch"]:
                        must(["switch", "-q", s["from_branch"]], root)
                apply_on_tree(cwd, s, rows, new_row, mapping, marker if s["running"] else None)
                must(["add", "-A", "--", "specs"], cwd)
                must(["commit", "-q", "-m", f"{ident(to_id(s['to_id']))}: {cycle_ids.RENUMBER_TAG} "
                                            f"({ident(to_id(s['from_id']))} → {ident(to_id(s['to_id']))})"], cwd)
                must(["branch", "-m", s["from_branch"], s["to_branch"]], root)
                if out(["rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{s['from_branch']}"], root):
                    pushed.append({"old": s["from_branch"], "new": s["to_branch"]})
                if s["worktree"]:
                    wt_notes.append(ui("crn_worktree", path=s["worktree"], branch=s["to_branch"]))
            must(["switch", "-q", main], root)
            run = next(s for s in data["shifts"] if s["running"])
            must(["checkout", run["to_branch"], "--", "specs/roadmap.md", cycle_ids.LOG_REL], root) \
                if out(["cat-file", "-e", f"{run['to_branch']}:specs/roadmap.md"], root) is not None \
                else must(["checkout", run["to_branch"], "--", cycle_ids.LOG_REL], root)
        except RuntimeError as exc:
            data["error"] = str(exc)
            return emit(args, data, lines + [ui("crn_git_failed", error=str(exc), start=start or "—")], 1)
    cmd = [sys.executable, str(HERE / "cycle-open.py"), "--create", args.insert, "--priority",
           "--before", fmt(threshold), "--json"] + (["--flow", "quick-flow"] if args.flow else []) \
        + (["--conventions", str(conv)] if args.conventions else [])
    r = subprocess.run(cmd, cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        opened = json.loads(r.stdout)
    except ValueError:
        opened = {"error": (r.stdout + r.stderr).strip()[-400:]}
    data.update({"opened": opened, "pushed": pushed, "worktrees": wt_notes})
    lines += wt_notes
    if pushed:
        lines.append(ui("crn_pushed"))
        lines.append("```")
        for p in pushed:
            lines += [f"git push -u origin {p['new']}", f"git push origin --delete {p['old']}"]
        lines.append("```")
    if r.returncode != 0:
        return emit(args, data, lines + [ui("crn_open_failed", error=opened.get("error", "?"),
                                            cmd=" ".join(cmd[1:]))], 1)
    lines.append(ui("crn_done", branch=opened.get("branch") or "—", folder=opened.get("folder"),
                    before=opened.get("roadmap_insert_before") or "—"))
    return emit(args, data, lines)


if __name__ == "__main__":
    sys.exit(main())
