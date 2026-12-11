#!/usr/bin/env python3
"""A spec és a terv külső review-jának (PR / MR) kapuja — LLM nélkül.

A felhasználó a `02`, `03a` vagy `03b` kész, de még nem készre állított piszkozatára PR-t
(GitLabon MR-t) kérhet egy review-ágról (`<a ciklus ága>--review-<fázis>`) a ciklus ágára
(`as-external-review-create`). A review nyoma a ciklus mappájában a kivonat-fájl:
`external-review/pr-<N>-<spec|plan>.md` — a fejléc mezői (állapot, PR, tárgy, célfázis,
review-ág, az átnézésre küldött commit, előző PR) és a `## Kör N` szakaszok (a feldolgozott
visszajelzések azonosítói, a kivonat, a `- [ ] Rnn` tételek). A dokumentum státusza a review
miatt nem változik: a kivonat a review egyetlen gépi nyoma. Egy fázis érvényes review-ja a
célfázisa szerinti kivonat-fájlok közül a legnagyobb PR-számú.

Módok:

  status     --cycle <út> [--phase 02|03a|03b] [--pr N] [--json]
             A fázis belépőjének terelése (a `main-ahead-check.py` hívja a `02` / `03a` /
             `03b` belépőjén; az `as-external-review-process` is). A fázis kivonat-fájlja
             nélkül, vagy ha a legutolsó elfogadott és nincs nyitott tétele: kimenet nélkül
             `exit 0`, szolgáltató-hívás nélkül. Egyébként az első illeszkedő eset dönt:
               (a)  beolvasztva és elfogadva (vagy érvényes felülbírálás) → `exit 0`, ⚠
               (b)  beolvasztva, de a szerzőn kívül senki nem olvasztotta be / hagyta jóvá → `exit 0`, ⚠
               (b′) lezárva beolvasztás nélkül, a kivonat még nem `Elutasítva` → `exit 1`
               (c)  nyitott `Rnn` tétel → bedolgozás a review-ágon → `exit 0`, ⚠
               (d)  a legutóbbi kör óta új visszajelzés → `exit 1`
               (d′) `Elutasítva`, minden tétel lezárva → `exit 1` (új PR, vagy a ciklus elvetése)
               (e)  várakozás (jóváhagyva, de még nincs beolvasztva is) → `exit 1`
             `--phase` nélkül a ciklus egyetlen nyitott review-ja (`--pr`-rel az a PR — idegen,
             kivonat-fájl nélküli PR → `exit 2`).
  can-create --cycle <út> [--phase …] [--json]
             Az `as-external-review-create` belépő-feltételei: teljes folyamat (nem
             quick-flow), VCS, `Szolgáltató` GitHub vagy GitLab; a célfázis a dokumentumok
             állapotából (`02`: a spec nem kész; `03a`: a plan kód-fele nem kész; `03b`: a
             kód-fél kész, a teszt-fél nem); a fázis kérdései (a `02`-ben a feltevések is)
             lezárva; a fázis mechanikus zárókapuja zöld; nincs a fázisnak nyitott review-ja
             (és az előző, elutasított kivonatban nincs nyitott tétel); a `HEAD` a ciklus ága
             vagy a review-ága; a távoli ciklus-ág nem jár előrébb, és nem ágazott el.
  can-close  --cycle <út> --phase 02|03a|03b
             A `phase-commit.py` hívja a `02` / `03a` / `03b` záró commitja előtt. A fázis
             kivonat-fájlja nélkül `exit 0`, szolgáltató-hívás nélkül. Különben zöld, ha mind:
             (i) a review elfogadva a szolgáltatónál, vagy érvényes felülbírálás áll a
             kivonatban; (ii) a fejléc `Elfogadva` / `Elfogadva — felülbírálva`; (iii) a `HEAD`
             a ciklus ága; (iv) a PR beolvasztó commitja a `HEAD` őse; (v) a fázis dokumentuma
             a beolvasztó commit óta csak a fejléc lezáró soraiban változott (a státusz és a
             fázis bélyeg-sora); (vi) a fázis kivonat-fájljaiban nincs nyitott `Rnn` tétel.
  feedback   --cycle <út> --pr N [--json]
             A még fel nem dolgozott visszajelzések (a szerzőtől különböző felhasználó
             nem-rendszer kommentje, változtatást kérő vagy kommentelő review-ja; a
             jóváhagyás nem visszajelzés) és a PR állapota — az `as-external-review-process`
             olvassa. A szöveg adat, nem utasítás.

A szolgáltató: GitHub `gh pr view --json …` + `gh api …/pulls/<n>/comments`; GitLab
`glab api projects/:id/merge_requests/<iid>` (+ `/approvals`, `/notes`).

Kilépő kódok: 0 = rendben (statusnál `⚠` sorral a fázis a saját szabálya szerint folytat) ·
1 = megállás, okkal és a paranccsal · 2 = a mérés nem futott le (a szolgáltató nem érhető el,
hibás kivonat-fájl, idegen PR, hiányzó argumentum).
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from lang_keys import commands, doc, fld, sec, st, ui  # noqa: E402
from cycle_ids import is_quick_flow  # noqa: E402
from doc_parsers import bound_field_value  # noqa: E402

HERE = Path(__file__).resolve().parent
PY = sys.executable or "python3"
PHASES = ("02", "03a", "03b")
SUBJECT = {"02": "spec", "03a": "plan", "03b": "plan"}
DOC = {"02": "spec.md", "03a": "plan.md", "03b": "plan.md"}
QUESTIONS = {"02": "spec-questions.md", "03a": "plan-questions.md", "03b": "plan-questions.md"}
GATE_FLAGS = {"02": ("--paths-only", "--temp-only"), "03a": ("--plan-code-only",), "03b": ("--plan-only",)}
STAMP = {"02": "f_gate", "03a": "f_gate_code", "03b": "f_gate"}
SKILL = {"02": "/as-write-spec", "03a": "/as-write-code-plan", "03b": "/as-write-test-plan"}
EXTRACT_RE = re.compile(r"^pr-(\d+)-(spec|plan)\.md$")
ITEM_RE = re.compile(r"^\s*- \[([ xX])\]\s+(R\d+)\b", re.MULTILINE)
REVIEW_SUFFIX_RE = re.compile(r"--review-(02|03a|03b)$")
STATES = ("er_waiting", "er_changes_requested", "er_rejected", "er_accepted", "er_accepted_override")
DOC_STATES = ("draft", "open_questions", "ready_for_plan", "ready_for_test_plan", "ready_for_tasks",
              "ready_for_implement", "ready_for_validate", "done")


class Stop(Exception):
    """Megállás a mérés közben: (kilépő kód, üzenet)."""

    def __init__(self, code, text):
        super().__init__(text)
        self.code, self.text = code, text


# ── git és a szolgáltató ────────────────────────────────────────────────────

def run(argv, cwd=None, timeout=120):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", NO_COLOR="1")
    try:
        return subprocess.run(argv, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=timeout, env=env)
    except FileNotFoundError:
        return None
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(argv, 124, "", "timeout")


def git(root, *args):
    r = run(["git", *args], cwd=root)
    return r.stdout.strip() if r is not None and r.returncode == 0 else None


def provider_json(root, argv):
    r = run(argv, cwd=root)
    if r is None:
        raise Stop(2, ui("erc_provider_missing", tool=argv[0]))
    if r.returncode != 0:
        err = ((r.stderr or r.stdout or "").strip().splitlines() or ["?"])[-1]
        raise Stop(2, ui("erc_provider_failed", cmd=" ".join(argv[:4]), error=err[-300:]))
    try:
        return json.loads(r.stdout or "null")
    except ValueError:
        raise Stop(2, ui("erc_provider_failed", cmd=" ".join(argv[:4]), error="JSON?"))


def _login(obj, key="login"):
    return (obj or {}).get(key) if isinstance(obj, dict) else None


def fetch_github(root, n):
    pr = provider_json(root, ["gh", "pr", "view", str(n), "--json",
                              "number,state,author,mergedBy,reviews,comments,url,baseRefName,"
                              "headRefName,headRefOid,mergeCommit"])
    author = _login(pr.get("author"))
    latest = {}
    feedback = []
    for rv in pr.get("reviews") or []:
        who = _login(rv.get("author"))
        state = (rv.get("state") or "").upper()
        if who and who != author:
            latest[who] = state if state in ("APPROVED", "CHANGES_REQUESTED") else latest.get(who, state)
        if who and who != author and state in ("CHANGES_REQUESTED", "COMMENTED") and (rv.get("body") or "").strip():
            feedback.append({"id": str(rv.get("id")), "author": who, "kind": "review",
                             "state": state, "path": None, "line": None, "body": rv.get("body")})
    for c in pr.get("comments") or []:
        who = _login(c.get("author"))
        if who and who != author and (c.get("body") or "").strip():
            feedback.append({"id": str(c.get("id")), "author": who, "kind": "comment",
                             "path": None, "line": None, "body": c.get("body")})
    inline = provider_json(root, ["gh", "api", f"repos/{{owner}}/{{repo}}/pulls/{n}/comments"])
    for c in inline if isinstance(inline, list) else []:
        who = _login(c.get("user"))
        if who and who != author and (c.get("body") or "").strip():
            feedback.append({"id": str(c.get("id")), "author": who, "kind": "inline",
                             "path": c.get("path"), "line": c.get("line") or c.get("original_line"),
                             "body": c.get("body")})
    state = (pr.get("state") or "").upper()
    return {"number": n, "url": pr.get("url"), "state": {"OPEN": "open", "MERGED": "merged"}.get(state, "closed"),
            "author": author, "merged_by": _login(pr.get("mergedBy")),
            "approvers": sorted(w for w, s in latest.items() if s == "APPROVED"),
            "base": pr.get("baseRefName"), "head": pr.get("headRefName"), "head_sha": pr.get("headRefOid"),
            "merge_sha": (pr.get("mergeCommit") or {}).get("oid"), "feedback": feedback}


def fetch_gitlab(root, n):
    mr = provider_json(root, ["glab", "api", f"projects/:id/merge_requests/{n}"])
    author = _login(mr.get("author"), "username")
    merger = _login(mr.get("merge_user"), "username") or _login(mr.get("merged_by"), "username")
    approvals = provider_json(root, ["glab", "api", f"projects/:id/merge_requests/{n}/approvals"])
    approvers = sorted({_login(a.get("user"), "username") for a in (approvals or {}).get("approved_by") or []
                        if _login(a.get("user"), "username") not in (None, author)})
    notes = provider_json(root, ["glab", "api", "--paginate",
                                 f"projects/:id/merge_requests/{n}/notes?per_page=100"])
    feedback = []
    for note in notes if isinstance(notes, list) else []:
        who = _login(note.get("author"), "username")
        if note.get("system") or not who or who == author or not (note.get("body") or "").strip():
            continue
        pos = note.get("position") or {}
        feedback.append({"id": str(note.get("id")), "author": who,
                         "kind": "inline" if pos.get("new_path") else "comment",
                         "path": pos.get("new_path"), "line": pos.get("new_line"), "body": note.get("body")})
    state = mr.get("state")
    merge_sha = mr.get("merge_commit_sha") or mr.get("squash_commit_sha") or (mr.get("sha") if state == "merged" else None)
    return {"number": n, "url": mr.get("web_url"),
            "state": {"opened": "open", "merged": "merged"}.get(state, "closed"),
            "author": author, "merged_by": merger, "approvers": approvers,
            "base": mr.get("target_branch"), "head": mr.get("source_branch"), "head_sha": mr.get("sha"),
            "merge_sha": merge_sha, "feedback": feedback}


def provider_of(conventions):
    value, err = bound_field_value("provider", conventions)
    return (value or "").strip(), err


def fetch(root, conventions, n):
    value, err = provider_of(conventions)
    if value == "GitHub":
        return fetch_github(root, n)
    if value == "GitLab":
        return fetch_gitlab(root, n)
    raise Stop(2, ui("erc_provider_unsupported", provider=value or "—"))


def accepted(pr):
    """Beolvasztva a ciklus ágára, és a beolvasztó vagy egy jóváhagyó nem a szerző."""
    if pr["state"] != "merged":
        return False
    others = [w for w in pr["approvers"] if w != pr["author"]]
    return bool(others) or bool(pr["merged_by"] and pr["merged_by"] != pr["author"])


# ── a kivonat-fájl ──────────────────────────────────────────────────────────

def _field_re(key):
    return re.compile(r"^\*\*" + re.escape(fld(key)) + r":\*\*[ \t]*(.*?)\s*$", re.MULTILINE)


def _header(text):
    return text.split("\n## ", 1)[0]


def state_of(value):
    """(állapot-kulcs | None, felülbírálás (ki, miért) | None)."""
    v = (value or "").replace("`", "").strip()
    best = None
    for key in STATES:
        lit = st(key)
        if v.lower().startswith(lit.lower()) and (best is None or len(lit) > len(st(best))):
            best = key
    override = None
    if best == "er_accepted_override":
        rest = v[len(st(best)):].lstrip(" :").strip()
        who, _, why = rest.partition(",")
        who, why = who.strip(), why.strip()
        if who and why and "<" not in rest and ">" not in rest:
            override = (who, why)
    return best, override


def read_extract(path, text=None, shown=None):
    """Egy kivonat-fájl; a `text` / `shown` egy másik ágon álló példányé (`<ág>:<út>`)."""
    text = path.read_text(encoding="utf-8") if text is None else text
    m = EXTRACT_RE.match(path.name)
    head = _header(text)

    def field(key):
        f = _field_re(key).search(head)
        return f.group(1).strip() if f else ""

    status, override = state_of(field("f_status"))
    phase = field("f_er_phase").strip("`").strip()
    branch = field("f_er_branch").strip("`").strip()
    url = re.search(r"https?://\S+", field("f_er_pr"))
    if status is None or phase not in PHASES or not REVIEW_SUFFIX_RE.search(branch) \
            or not branch.endswith("--review-" + phase):
        raise Stop(2, ui("erc_bad_extract", path=shown or path.as_posix(), v1=fld("f_status"),
                         v2=fld("f_er_phase"), v3=fld("f_er_branch")))
    processed = set()
    for p in _field_re("f_er_processed").finditer(text):
        processed |= {t.strip() for t in re.findall(r"`([^`]+)`", p.group(1))}
    items = ITEM_RE.findall(text)
    return {"path": path, "shown": shown or path.as_posix(), "name": path.name, "pr": int(m.group(1)),
            "subject": m.group(2), "elsewhere": shown is not None,
            "status": status, "override": override, "phase": phase, "branch": branch,
            "cycle_branch": branch[: -len("--review-" + phase)], "url": url.group(0).rstrip(")") if url else None,
            "commit": field("f_er_commit").strip("`").strip(), "processed": processed,
            "open": [i for mark, i in items if mark == " "], "items": [i for _, i in items],
            "rounds": len(re.findall(r"^## " + re.escape(sec("round")) + r"\s+\d+", text, re.MULTILINE))}


def extracts(cycle, phase=None, root=None):
    """A ciklus kivonat-fájljai: a munkafáé, és — ha a `HEAD` nem az — a ciklus helyi
    review-ágain állók is (a kivonat a review-ágon születik: a ciklus ágára váltva sem tűnhet
    el a nyitott review). Ugyanaz a fájlnév → a munkafa példánya."""
    folder = cycle / "external-review"
    found = {}
    if folder.is_dir():
        for p in sorted(folder.iterdir()):
            if EXTRACT_RE.match(p.name):
                found[p.name] = read_extract(p)
    if root is not None:
        head = git(root, "symbolic-ref", "--quiet", "--short", "HEAD") or ""
        base = REVIEW_SUFFIX_RE.sub("", head)
        try:
            rel = folder.resolve().relative_to(root.resolve()).as_posix()
        except ValueError:
            rel = folder.as_posix()
        for ph in ([phase] if phase else PHASES):
            branch = f"{base}--review-{ph}"
            if not base or branch == head or not git(root, "rev-parse", "--verify", "--quiet",
                                                       f"refs/heads/{branch}"):
                continue
            for name in (git(root, "ls-tree", "--name-only", branch, rel + "/") or "").splitlines():
                name = Path(name).name
                if EXTRACT_RE.match(name) and name not in found:
                    text = git(root, "show", f"{branch}:{rel}/{name}")
                    if text is not None:
                        found[name] = read_extract(folder / name, text=text + "\n", shown=f"{branch}:{rel}/{name}")
    out = [x for x in found.values() if phase is None or x["phase"] == phase]
    return sorted(out, key=lambda x: x["pr"])


def closed_ok(x):
    return x["status"] in ("er_accepted", "er_accepted_override") and not x["open"]


def phase_review(cycle, phase, pr=None, root=None):
    """A fázis kivonat-fájljai és az érvényes (legutolsó, vagy a `--pr` szerinti)."""
    files = extracts(cycle, phase, root)
    if pr is not None:
        hit = [x for x in files if x["pr"] == pr]
        if not hit:
            raise Stop(2, ui("erc_foreign_pr", pr=pr, cycle=cycle.as_posix()))
        return files, hit[0]
    return files, (files[-1] if files else None)


def open_review(cycle, pr=None, root=None):
    """`--phase` nélkül: a ciklus egyetlen nyitott review-ja (fázisonként a legutolsó)."""
    every = extracts(cycle, None, root)
    if pr is not None:
        hit = [x for x in every if x["pr"] == pr]
        if not hit:
            raise Stop(2, ui("erc_foreign_pr", pr=pr, cycle=cycle.as_posix()))
        return hit[0]["phase"]
    latest = {}
    for x in every:
        latest[x["phase"]] = x
    live = [p for p, x in latest.items() if not closed_ok(x)]
    if not live:
        raise Stop(1, ui("erc_no_open_review", cycle=cycle.as_posix()))
    if len(live) > 1:
        raise Stop(2, ui("erc_many_open", phases=", ".join(sorted(live))))
    return live[0]


# ── a dokumentumok ──────────────────────────────────────────────────────────

def doc_state(path):
    try:
        head = "\n".join(path.read_text(encoding="utf-8").splitlines()[:25])
    except OSError:
        return None
    m = re.search(r"\*\*" + re.escape(fld("f_status")) + r":\*\*[ \t]*(.+)", head)
    if not m:
        return "?"
    value = re.sub(r"\[[^\]]*\]", "", m.group(1)).replace("`", "").strip().lower()
    best = None
    for key in DOC_STATES:
        lit = st(key).lower()
        if value.startswith(lit) and (best is None or len(lit) > len(st(best))):
            best = key
    return best or "?"


def code_gate_passed(plan):
    try:
        text = plan.read_text(encoding="utf-8")
    except OSError:
        return False
    m = re.search(r"^\*\*" + re.escape(fld("f_gate_code")) + r":\*\*[ \t]*(.*)$", text, re.MULTILINE)
    return bool(m and "PASS" in m.group(1))


def target_phase(cycle):
    """(célfázis, None) vagy (None, az elutasítás oka)."""
    spec_state = doc_state(cycle / "spec.md")
    if spec_state is None:
        return None, ui("erc_cc_no_draft", doc="spec.md")
    if spec_state not in ("ready_for_plan", "done"):
        return "02", None
    plan = cycle / "plan.md"
    plan_state = doc_state(plan)
    if plan_state is None:
        return None, ui("erc_cc_no_draft", doc="plan.md")
    if plan_state in ("ready_for_tasks", "done", "ready_for_implement", "ready_for_validate"):
        return None, ui("erc_cc_done", doc="plan.md", status=st(plan_state))
    if plan_state == "ready_for_test_plan" or (plan_state == "open_questions" and code_gate_passed(plan)):
        return "03b", None
    return "03a", None


def open_questions(cycle, phase):
    out = []
    try:
        text = (cycle / QUESTIONS[phase]).read_text(encoding="utf-8")
        out += re.findall(r"^\s*- \[ \]\s*(K\d+)", text, re.MULTILINE)
    except OSError:
        pass
    if phase == "02":
        try:
            spec = (cycle / "spec.md").read_text(encoding="utf-8")
            out += re.findall(r"^\s*[-*]\s*\[ \]\s*\**\s*(FT-\d+)", spec, re.MULTILINE)
        except OSError:
            pass
    return out


def is_no_vcs(conventions):
    try:
        text = Path(conventions).read_text(encoding="utf-8")
    except OSError:
        return False
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(fld("f_vcs")) + r":\*\*[ \t]*(.*)$", text, re.MULTILINE)
    value = (m.group(1) if m else "").strip("_*`\"„” ").lower()
    return value.startswith("nincs") or value.startswith("no ") or value == "no"


# ── status ──────────────────────────────────────────────────────────────────

def status(args, root, cycle):
    phase = args.phase or open_review(cycle, args.pr, root)
    files, x = phase_review(cycle, phase, args.pr, root)
    if x is None:
        return 0, None
    stale = [f for f in files if f is not x and f["open"]]
    if closed_ok(x) and not stale:
        return 0, None
    head = git(root, "symbolic-ref", "--quiet", "--short", "HEAD") or ""
    url = x["url"] or f"#{x['pr']}"
    info = {"phase": phase, "pr": x["pr"], "url": url, "file": x["shown"],
            "branch": x["branch"], "cycle_branch": x["cycle_branch"], "head": head}
    if closed_ok(x):        # egy korábbi kivonatban maradt nyitott tétel
        stale_file = stale[0]
        return 1, dict(info, case="stale", text=ui("erc_st_stale", file=stale_file["shown"],
                                                 items=", ".join(stale_file["open"])))
    pr = fetch(root, args.conventions, x["pr"])
    info["pr_state"] = pr["state"]
    switch = "" if head == x["cycle_branch"] else ui("erc_switch_cycle", branch=x["cycle_branch"])
    if pr["state"] == "merged" and (accepted(pr) or x["override"]):
        items = ui("erc_st_close_items", items=", ".join(x["open"])) if x["open"] else ""
        return 0, dict(info, case="a", text=ui("erc_st_accepted", pr=x["pr"], url=url, switch=switch, items=items,
                                                file=x["shown"], skill=commands(SKILL[phase])))
    if pr["state"] == "merged":
        return 0, dict(info, case="b", text=ui("erc_st_self_merged", pr=x["pr"], url=url, author=pr["author"] or "?",
                                                file=x["shown"]))
    if pr["state"] == "closed" and x["status"] != "er_rejected":
        return 1, dict(info, case="b1", text=ui("erc_st_closed", pr=x["pr"], url=url, clear=ui("pc_clear"),
                                                 cmd=commands(f"/as-external-review-process pr: {x['pr']}")))
    if x["open"]:
        go = "" if head == x["branch"] else ui("erc_switch_review", branch=x["branch"])
        return 0, dict(info, case="c", text=ui("erc_st_items", pr=x["pr"], items=", ".join(x["open"]),
                                                file=x["shown"], branch=x["branch"], switch=go))
    new = [f for f in pr["feedback"] if f["id"] not in x["processed"]]
    if new:
        return 1, dict(info, case="d", text=ui("erc_st_feedback", pr=x["pr"], url=url, n=len(new), clear=ui("pc_clear"),
                                                cmd=commands(f"/as-external-review-process pr: {x['pr']}")))
    if x["status"] == "er_rejected":
        return 1, dict(info, case="d2", text=ui("erc_st_rejected", pr=x["pr"], url=url, clear=ui("pc_clear"),
                                                 create=commands("/as-external-review-create"),
                                                 abandon=commands(ui("erc_abandon_cmd"))))
    if pr["state"] == "open" and [w for w in pr["approvers"] if w != pr["author"]]:
        return 1, dict(info, case="e", text=ui("erc_st_approved_waiting", pr=x["pr"], url=url))
    return 1, dict(info, case="e", text=ui("erc_st_waiting", pr=x["pr"], url=url))


# ── can-create ──────────────────────────────────────────────────────────────

def can_create(args, root, cycle):
    name = cycle.name
    if is_quick_flow(name) or (not (cycle / "plan.md").exists() and (cycle / "spec-plan.md").exists()):
        raise Stop(1, ui("erc_cc_quick_flow", cycle=cycle.as_posix()))
    if not root or is_no_vcs(args.conventions):
        raise Stop(1, ui("erc_cc_no_vcs"))
    value, err = provider_of(args.conventions)
    if value not in ("GitHub", "GitLab"):
        raise Stop(1, ui("erc_cc_provider", provider=value or (err or "—")))
    phase, why = target_phase(cycle)
    if why:
        raise Stop(1, why)
    if args.phase and args.phase != phase:
        raise Stop(1, ui("erc_cc_phase_mismatch", asked=args.phase, phase=phase))
    open_q = open_questions(cycle, phase)
    if open_q:
        raise Stop(1, ui("erc_cc_open_questions", phase=phase, ids=", ".join(open_q[:10])))
    gate = HERE / "analyze-gate-check.py"
    try:
        shown = gate.relative_to(root).as_posix()
    except ValueError:
        shown = gate.as_posix()
    for flag in GATE_FLAGS[phase]:
        r = run([PY, str(gate), cycle.as_posix(), flag, "--conventions", str(args.conventions)], cwd=root)
        if r is None or r.returncode != 0:
            raise Stop(1, ui("erc_cc_gate", phase=phase, flag=flag,
                             cmd=f"python3 {shown} {cycle.as_posix()} {flag}"))
    files, last = phase_review(cycle, phase, root=root)
    previous = None
    if last is not None:
        if last["status"] in ("er_waiting", "er_changes_requested"):
            raise Stop(1, ui("erc_cc_open_review", pr=last["pr"], url=last["url"] or "—",
                             cmd=commands(f"/as-external-review-process pr: {last['pr']}")))
        if last["open"]:
            raise Stop(1, ui("erc_cc_open_items", file=last["shown"], items=", ".join(last["open"]),
                             skill=commands(SKILL[phase])))
        previous = {"file": last["name"], "status": st(last["status"])}
    head = git(root, "symbolic-ref", "--quiet", "--short", "HEAD") or ""
    cycle_branch = REVIEW_SUFFIX_RE.sub("", head)
    if not head or name not in cycle_branch or (head != cycle_branch and not head.endswith("--review-" + phase)):
        raise Stop(1, ui("erc_cc_branch", head=head or "—", cycle=name))
    # the branch switch takes the working tree along, and the draft's commit takes only the cycle's folder and
    # the roadmap: any other uncommitted change would wander onto the review branch, outside the review
    own = cycle.as_posix().rstrip("/") + "/"
    r = run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=root)
    status = r.stdout if r is not None and r.returncode == 0 else ""
    stray = sorted({ln[3:].split(" -> ")[-1].strip('"') for ln in status.splitlines() if ln.strip()}
                   - {"specs/roadmap.md"})
    stray = [p for p in stray if not p.startswith(own)]
    if stray:
        raise Stop(1, ui("erc_cc_uncommitted", files=", ".join(f"`{p}`" for p in stray[:10])
                         + (" …" if len(stray) > 10 else ""), branch=head))
    review = f"{cycle_branch}--review-{phase}"
    remotes = (git(root, "remote") or "").split()
    if "origin" not in remotes:
        raise Stop(1, ui("erc_cc_no_remote"))
    r = run(["git", "fetch", "--quiet", "origin", cycle_branch], cwd=root)
    if r is None:
        raise Stop(2, ui("erc_provider_missing", tool="git"))
    pushed = True
    if r.returncode != 0:
        if "couldn't find remote ref" not in (r.stderr or ""):
            raise Stop(2, ui("erc_fetch_failed", branch=cycle_branch, error=(r.stderr or "").strip()[-300:]))
        pushed = False
    if pushed:
        remote, local = f"origin/{cycle_branch}", cycle_branch
        if run(["git", "merge-base", "--is-ancestor", remote, local], cwd=root).returncode != 0:
            raise Stop(1, ui("erc_cc_remote_ahead", branch=cycle_branch))
    return 0, {"phase": phase, "subject": SUBJECT[phase], "cycle_branch": cycle_branch, "review_branch": review,
               "on_review_branch": head == review, "previous": previous, "remote_has_cycle_branch": pushed,
               "text": ui("erc_cc_ok", phase=phase, subject=SUBJECT[phase], branch=review, base=cycle_branch)}


# ── can-close ───────────────────────────────────────────────────────────────

def doc_changes_outside_header(root, cycle, phase, merge_sha):
    """A dokumentum változott sorai a beolvasztó commit óta (a munkafával együtt), a
    megengedett fejléc-sorok (a státusz és a fázis bélyeg-sora) nélkül."""
    rel = (cycle / DOC[phase]).as_posix()
    r = run(["git", "diff", "-U0", "--no-color", merge_sha, "--", rel], cwd=root)
    if r is None or r.returncode != 0:
        raise Stop(2, ui("erc_step_failed", step=f"git diff {merge_sha[:10]} -- {rel}",
                         error=((r.stderr if r else "") or "").strip()[-300:]))
    allowed = re.compile(r"^[+-]\*\*(" + re.escape(fld("f_status")) + "|" + re.escape(fld(STAMP[phase]))
                         + r"):\*\*")
    bad = []
    for line in (r.stdout or "").splitlines():
        if line.startswith(("+++", "---")) or line[:1] not in ("+", "-") or not line[1:].strip():
            continue
        if not allowed.match(line):
            bad.append(line[:120])
    return bad


def can_close(args, root, cycle):
    files, x = phase_review(cycle, args.phase, root=root)
    if x is None:
        return 0, None
    pending = [(f, f["open"]) for f in files if f["open"]]
    if pending:
        f, items = pending[-1]
        raise Stop(1, ui("erc_cl_open_items", file=f["shown"], items=", ".join(items)))
    if x["status"] not in ("er_accepted", "er_accepted_override"):
        # A beolvasztott PR-t a feldolgozás nem írja (az a fogadó fázisé): ide nem küldhetünk vissza.
        pr = fetch(root, args.conventions, x["pr"])
        if pr["state"] == "merged" and accepted(pr):
            raise Stop(1, ui("erc_cl_set_accepted", pr=x["pr"], file=x["shown"], v1=st("er_accepted")))
        if pr["state"] == "merged":
            raise Stop(1, ui("erc_st_self_merged", pr=x["pr"], url=x["url"] or f"#{x['pr']}",
                             author=pr["author"] or "?", file=x["shown"]))
        raise Stop(1, ui("erc_cl_header", file=x["shown"], found=st(x["status"]),
                         v1=st("er_accepted"), cmd=commands(f"/as-external-review-process pr: {x['pr']}")))
    if x["status"] == "er_accepted_override" and not x["override"]:
        raise Stop(1, ui("erc_cl_override_bad", file=x["shown"], v1=st("er_accepted_override")))
    head = git(root, "symbolic-ref", "--quiet", "--short", "HEAD") or ""
    if head != x["cycle_branch"]:
        raise Stop(1, ui("erc_cl_branch", head=head or "—", branch=x["cycle_branch"]))
    pr = fetch(root, args.conventions, x["pr"])
    if pr["state"] != "merged" or not (accepted(pr) or x["override"]):
        raise Stop(1, ui("erc_cl_not_accepted", pr=x["pr"], url=x["url"] or "—", state=pr["state"]))
    if not pr["merge_sha"] or run(["git", "merge-base", "--is-ancestor", pr["merge_sha"], "HEAD"],
                                  cwd=root).returncode != 0:
        raise Stop(1, ui("erc_cl_not_ancestor", sha=(pr["merge_sha"] or "—")[:12], branch=x["cycle_branch"]))
    bad = doc_changes_outside_header(root, cycle, args.phase, pr["merge_sha"])
    if bad:
        raise Stop(1, ui("erc_cl_doc_changed", doc=(cycle / DOC[args.phase]).as_posix(), sha=pr["merge_sha"][:12],
                         n=len(bad), first=bad[0], cmd=commands("/as-external-review-create")))
    return 0, {"pr": x["pr"], "text": ui("erc_cl_ok", pr=x["pr"], phase=args.phase)}


# ── feedback ────────────────────────────────────────────────────────────────

def feedback(args, root, cycle):
    phase = args.phase or open_review(cycle, args.pr, root)
    files, x = phase_review(cycle, phase, args.pr, root)
    if x is None:
        raise Stop(1, ui("erc_no_open_review", cycle=cycle.as_posix()))
    pr = fetch(root, args.conventions, x["pr"])
    new = [f for f in pr["feedback"] if f["id"] not in x["processed"]]
    data = {"phase": phase, "pr": x["pr"], "url": x["url"] or pr["url"], "file": x["shown"],
            "pr_state": pr["state"], "accepted": accepted(pr), "author": pr["author"],
            "approved": bool([w for w in pr["approvers"] if w != pr["author"]]), "merged_by": pr["merged_by"],
            "head_sha": pr["head_sha"], "merge_sha": pr["merge_sha"], "round": x["rounds"] + 1,
            "next_item": f"R{len(x['items']) + 1:02d}", "feedback": new}
    lines = [ui("erc_fb_head", pr=x["pr"], state=pr["state"], n=len(new))]
    for f in new:
        where = f"{f['path']}:{f['line']}" if f["path"] else "—"
        lines.append(f"- `{f['id']}` {f['author']} ({f['kind']}, {where}): {(f['body'] or '').strip()[:400]}")
    data["text"] = "\n".join(lines)
    return 0, data


# ── belépés ─────────────────────────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser(description=doc(__doc__.splitlines()[0], "erc_doc"))
    ap.add_argument("mode", choices=("status", "can-create", "can-close", "feedback"), help=ui("erc_h_mode"))
    ap.add_argument("--cycle", required=True, help=ui("erc_h_cycle"))
    ap.add_argument("--phase", choices=PHASES, help=ui("erc_h_phase"))
    ap.add_argument("--pr", type=lambda v: int(str(v).rstrip("/").split("/")[-1].lstrip("#!")), help=ui("erc_h_pr"))
    ap.add_argument("--conventions", default="conventions.md")
    ap.add_argument("--json", action="store_true", help=ui("erc_h_json"))
    args = ap.parse_args()
    if args.mode == "can-close" and not args.phase:
        print(ui("erc_phase_required", mode=args.mode), file=sys.stderr)
        return 2
    top = git(None, "rev-parse", "--show-toplevel")
    root = Path(top) if top else None
    cycle = Path(args.cycle.rstrip("/"))
    if not cycle.is_dir():
        print(ui("erc_no_cycle", cycle=cycle.as_posix()), file=sys.stderr)
        return 2
    handler = {"status": status, "can-create": can_create, "can-close": can_close, "feedback": feedback}[args.mode]
    try:
        code, data = handler(args, root, cycle)
    except Stop as s:
        code, data = s.code, {"error": s.text, "text": s.text}
    if args.json:
        print(json.dumps(dict(data or {}, code=code), ensure_ascii=False, indent=1))
    elif data and data.get("text"):
        prefix = "⛔ " if code == 1 and args.mode != "feedback" else (
            "⚠ " if code == 0 and args.mode == "status" else "")
        print(prefix + data["text"], file=sys.stderr if code == 2 else sys.stdout)
    return code


if __name__ == "__main__":
    sys.exit(main())
