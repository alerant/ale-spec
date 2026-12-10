#!/usr/bin/env python3
"""A szolgáltatónál beolvasztott PR utáni lezárás (`/as-finish-pr`) — determinisztikusan.

Miért kell: PR-es úton a beolvasztást sokszor a szolgáltató felületén nyomják meg, és a
CI-ben nem fut alespec. A ciklus lezárása (`✅`) ilyenkor már a PR-rel bejött (az
`/as-create-pr` írja a ciklus ágára); a fejlesztő gépén csak az marad, hogy a beolvasztás
tényét a szolgáltatótól megtudjuk, és a fő ágat behozzuk. Validálás itt nincs: az a CI dolga.

Ciklus nélkül (a mostani ág egy `/as-project-setup` ága, a PR-jét az `/as-create-pr` nyitotta)
a mostani ág PR-jét nézi; a roadmap-ellenőrzés ilyenkor kimarad.

Lépések:
  1. a ciklus ága: a mostani ág, ha a ciklus nevét hordozza; különben a helyi, majd a távoli
     ágak közül az, amelyik a ciklus nevét hordozza (a külső review `--review-` ágai nélkül);
  2. a PR állapota a `conventions.md` szolgáltatója szerint: GitHub →
     `gh pr list --head <ág> --state all --json number,state,url`, GitLab →
     `glab mr list --source-branch <ág> --all -F json`; más szolgáltatónál a script nem
     kérdezhet (`exit 3`) — a felhasználó a felületen nézi meg, és `--merged`-del futtatja újra;
  3. beolvasztott PR → a munkafa tiszta-e, `git fetch origin <fő ág>`, `git switch <fő ág>`,
     `git merge --ff-only origin/<fő ág>`;
  4. a fő ág roadmapján lezárt-e a ciklus (`✅`) — ha nem (a PR egy korábbi keret-verzióval
     nyílt), egy figyelmeztető sor a pótlás módjával; a kilépő kód ettől nem változik.

Kilépő kód: 0 = a PR beolvadt, a fő ág behozva · 1 = STOP (a PR még nyitott, beolvasztás
nélkül lezárult, nincs PR, a lekérdezés bukott, piszkos munkafa, a behozás bukott) — az ok és
a teendő a kimenetben · 2 = használati hiba · 3 = a szolgáltatótól nem kérdezhető.

Használat (a projekt gyökeréből):

    python3 <platform-scripts-mappa>/finish-pr.py [specs/cycle-NN-<cycle-name>] [--merged]
                                                  [--conventions conventions.md]
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lang_keys import commands, doc, fld, ui  # noqa: E402


AGENT_DIRS = (".claude", ".github/agents", ".github/skills", ".github/scripts", ".cursor", ".agents", ".codex")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")


def _conv_field(conventions, key):
    try:
        text = Path(conventions).read_text(encoding="utf-8")
    except OSError:
        return None
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.*)$", text, re.MULTILINE)
    return m.group(1).strip() if m else None


def main_branch(conventions):
    m = re.match(r"[\w./-]+", (_conv_field(conventions, "f_main_branch") or "").strip("`").strip())
    return m.group(0) if m else "main"


def provider(conventions):
    return (_conv_field(conventions, "f_provider") or "").strip("`*_ ")


def cycle_branch(name):
    """A ciklus ága: a mostani, ha a ciklus nevét hordozza; különben a helyi, majd a távoli ágak közül."""
    cur = git("symbolic-ref", "--quiet", "--short", "HEAD").stdout.strip()
    if name in cur and "--review-" not in cur:
        return cur
    for pattern, strip in (("refs/heads", ""), ("refs/remotes/origin", "origin/")):
        refs = git("for-each-ref", "--format=%(refname:short)", pattern).stdout.split()
        hits = sorted(r[len(strip):] for r in refs if name in r and "--review-" not in r
                      and r.startswith(strip))
        if hits:
            return hits[0]
    return None


def branch_tip(branch):
    """Az ág mai csúcsa: az `origin/<ág>` (a `git fetch` után), annak híján a helyi ág."""
    git("fetch", "-q", "origin", branch)
    for ref in (f"refs/remotes/origin/{branch}", f"refs/heads/{branch}"):
        r = git("rev-parse", "--verify", "--quiet", ref)
        if r.returncode == 0:
            return r.stdout.strip()
    return None


def pr_state(prov, branch):
    """(állapot: merged | open | closed | stale | none, url) vagy (None, hiba-szöveg) — a szolgáltatótól.

    Ugyanarról az ágról több PR is lehetett (egy korábbi beolvadt, utána újabb commitok és új PR):
    a nyitott PR dönt elsőként; beolvasztottnak csak az a PR számít, amelynek a feje az ág mai
    csúcsa — ha csak régebbi fejű beolvasztott PR van, `stale` (az újabb commitokhoz nincs PR)."""
    low = prov.lower()
    if low == "github":
        tool, argv = "gh", ["gh", "pr", "list", "--head", branch, "--state", "all",
                            "--json", "number,state,url,headRefOid"]
        norm = {"MERGED": "merged", "OPEN": "open", "CLOSED": "closed"}
        url_key, head_key = "url", "headRefOid"
    elif low == "gitlab":
        tool, argv = "glab", ["glab", "mr", "list", "--source-branch", branch, "--all", "-F", "json"]
        norm = {"merged": "merged", "opened": "open", "closed": "closed", "locked": "open"}
        url_key, head_key = "web_url", "sha"
    else:
        return "unknown", None
    try:
        r = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    except (OSError, subprocess.SubprocessError) as e:
        return None, (tool, str(e))
    if r.returncode != 0:
        return None, (tool, (r.stderr or r.stdout).strip()[-300:])
    try:
        items = json.loads(r.stdout or "[]")
    except ValueError:
        return None, (tool, (r.stdout or "").strip()[-300:])
    states = [(norm.get(str(i.get("state")), "closed"), i.get(url_key) or "", i.get(head_key) or "")
              for i in items or []]
    opened = [url for st, url, _ in states if st == "open"]
    if opened:
        return "open", opened[0]
    merged = [(url, head) for st, url, head in states if st == "merged"]
    if merged:
        tip = branch_tip(branch)
        hit = [url for url, head in merged if not tip or not head or head == tip]
        if hit:
            return "merged", hit[0]
        return "stale", merged[0][0]
    closed = [url for st, url, _ in states if st == "closed"]
    if closed:
        return "closed", closed[0]
    return "none", None


def roadmap_closed(name):
    """True / False — a ciklus címsora a roadmapban; None, ha nincs roadmap vagy címsor."""
    from cycle_ids import heading_matches, parse
    roadmap = Path("specs/roadmap.md")
    cid = parse(name)
    if not cid or not roadmap.is_file():
        return None
    for line in roadmap.read_text(encoding="utf-8").splitlines():
        if line.lstrip().startswith("#") and heading_matches(line.strip(), cid):
            return "✅" in line or bool(re.search(r"\((?:kész|done|lezárva|closed)\)", line, re.IGNORECASE))
    return None


def main():
    ap = argparse.ArgumentParser(description=doc(__doc__.split("\n")[0], "fp_doc"))
    ap.add_argument("cycle", nargs="?")
    ap.add_argument("--merged", action="store_true")
    ap.add_argument("--conventions", default="conventions.md")
    a = ap.parse_args()
    if a.cycle:
        name = Path(a.cycle).name
        if not Path(a.cycle).is_dir():
            print(ui("fp_no_cycle", cycle=a.cycle), file=sys.stderr)
            return 2
        branch = cycle_branch(name)
        if branch is None:
            print(ui("fp_no_branch", cycle=name))
            return 1
    else:
        name = None
        branch = git("symbolic-ref", "--quiet", "--short", "HEAD").stdout.strip()
        if not branch or branch == main_branch(a.conventions):
            print(ui("fp_no_setup_branch", branch=branch or "HEAD"))
            return 1
    if not a.merged:
        prov = provider(a.conventions)
        state, url = pr_state(prov, branch)
        if state is None:
            tool, err = url
            print(ui("fp_query_failed", tool=tool, err=err))
            return 1
        if state == "unknown":
            print(ui("fp_unknown_provider", provider=prov or "—"))
            return 3
        if state == "none":
            print(commands(ui("fp_no_pr", branch=branch)))
            return 1
        if state == "open":
            print(commands(ui("fp_open" if name else "fp_open_setup", url=url, branch=branch)))
            return 1
        if state == "closed":
            print(commands(ui("fp_closed", url=url)))
            return 1
        if state == "stale":
            print(commands(ui("fp_stale", url=url, branch=branch)))
            return 1
        print(ui("fp_merged", url=url))
    else:
        print(ui("fp_merged_told", branch=branch))
    dirty = [l for l in git("status", "--porcelain").stdout.splitlines() if l.strip()]
    if dirty:
        print(ui("fp_dirty", files=", ".join(l[3:] for l in dirty[:8])))
        return 1
    main_b = main_branch(a.conventions)
    has_origin = git("remote", "get-url", "origin").returncode == 0
    steps = ([("fetch", "-q", "origin", main_b)] if has_origin else []) + [("switch", "-q", main_b)]
    if has_origin:
        steps.append(("merge", "-q", "--ff-only", f"origin/{main_b}"))
    # the local secret files across the switch and the merge: a commit that took one out of tracking would
    # delete the developer's own copy — it is written back (secrets_env.restore_local_files)
    from secrets_env import local_files, restore_local_files
    top = git("rev-parse", "--show-toplevel").stdout.strip() or "."
    before = local_files(top)
    for step in steps:
        r = git(*step)
        if r.returncode != 0:
            restored = restore_local_files(top, before)
            if restored:
                print(ui("gp_secrets_restored", files=", ".join(restored)))
            print(ui("fp_pull_failed", main=main_b, cmd="git " + " ".join(s for s in step if s != "-q"),
                     err=(r.stderr or r.stdout).strip()[-300:]))
            return 1
    restored = restore_local_files(top, before)
    if restored:
        print(ui("gp_secrets_restored", files=", ".join(restored)))
    sha = git("log", "-1", "--format=%h %s").stdout.strip()
    print(ui("fp_main_ready", main=main_b, sha=sha))
    # a fő ágon még követett ágens-fájlok (egy korábbi telepítés commitja): a váltás a régi keretet hozta
    # vissza a munkafára — az újratelepítés teszi helyre
    tracked = [d for d in AGENT_DIRS if git("ls-files", "--", d).stdout.strip()]
    if tracked:
        print(ui("fp_tracked_agent_files", main=main_b, dirs=", ".join(tracked)))
    # egy korábban követett, azóta a követésből kivett keret (`git rm --cached` a beolvasztott ágon): a
    # fő ág behozása a lemezről is törli — a nyilvántartás hiánya ennek a jele
    elif not (HERE.parent / "alespec-install.json").is_file():
        print(ui("fp_framework_gone", main=main_b))
    if name is None:
        return 0
    closed = roadmap_closed(name)
    if closed:
        print(ui("fp_roadmap_closed"))
    else:
        print(ui("fp_roadmap_open", cycle=name))
    return 0


if __name__ == "__main__":
    sys.exit(main())
