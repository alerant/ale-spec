#!/usr/bin/env python3
"""A spec és a teljes terv külső review-jának (PR / MR) kapuja — LLM nélkül.

A review-kör gazdája a PR feladója (a felhasználó). A `02` kész, de még nem készre állított
spec-piszkozatára, illetve a teljes tervre (a `03b` végén, amikor a terv egyébként `Task írásra
kész` lenne: kód-terv + teszt-terv együtt) PR-t (GitLabon MR-t) kérhet egy review-ágról
(`<a ciklus ága>--review-<02|03b>`) a ciklus ágára (`as-external-review-create`). A kolléga a
szolgáltatónál kommentel, kérdez, jóváhagy. A kör nyoma a ciklus mappájában az eredményfájl:
`spec-pr-result-<N>.md` / `plan-pr-result-<N>.md` — a fejléc mezői (állapot, PR, tárgy,
célfázis, review-ág, az átnézésre küldött commit, előző PR) és a `## Kör N` szakaszok (a
feldolgozott visszajelzések azonosítói, a megjegyzések kivonata, a `- [ ] Rnn` tételek). A review alatt a
dokumentum (spec.md / plan.md) státusza `PR feldolgozás alatt`, és a ciklust semmi más nem
mozdíthatja: csak az `as-external-review-process` (interjú a megjegyzésekről → tételek), a
tárgy fázisa a review-ágon (a tételek bedolgozása), és a ciklus elvetése.

A PR a teljes dokumentumot mutatja: a `start` a review-ág nyitása ELŐTT leveszi a dokumentumot a
ciklus ágáról (`cycle-NN: <fázis>-review-start`, a munkafában marad), a review-ág visszarakja — a
PR háromágú diffje így a dokumentum minden sora, új fájlként, akkor is, ha a dokumentum (vagy egy
része) korábban már a ciklus ágán volt. Review alatt a ciklus ágán nincs meg a dokumentum, és a
review-ágon csak a dokumentum, az eredményfájl, a tárgy review-pontjainak kimenete és a két
generált fájl (`cycle-status.md`, `ale-spec.version`) változhat: commitkor a `phase-commit.py`
őrzi, a zárásnál a `close`.

A kör vége: a PR-en a szerzőn kívüli jóváhagyás a review-ág UTOLSÓ commitja után, minden tétel
bedolgozva, nincs feldolgozatlan megjegyzés → a process beolvasztja a PR-t a szolgáltatónál,
átvált a ciklus ágára, és lezárja a fázist (spec: `Tervezésre kész`, terv: `Task írásra
kész`). Beolvasztás nélkül lezárt PR = elutasítás: a process a ciklus ágára hozza a piszkozatot
és az eredményfájlt, a dokumentum `Piszkozat` lesz, a review-ág törlődik; a bedolgozás után új
review kérhető.

Módok:

  status     --cycle <út> [--phase 02|03a|03b] [--pr N] [--json]
             A tárgy fázisának belépője (`02` → spec; `03a` / `03b` → a terv review-ja) —
             szolgáltató-hívás nélkül. Eredményfájl nélkül, vagy lezárt kör mellett kimenet
             nélkül `exit 0`. Élő review (Várakozik / Változtatás kérve): nyitott `Rnn`
             tétellel `exit 0` + ⚠ (bedolgozás a review-ágon), anélkül `exit 1` (csak a
             process visz tovább). Elutasított kör nyitott tétellel: `exit 0` + ⚠ (bedolgozás
             a ciklus ágán).
  lock       --cycle <út> [--phase 02|03a|03b] [--json]
             A ciklus zárja minden más parancs belépőjén: élő review (az eredményfájl, a
             review-ág, vagy a `PR feldolgozás alatt` státusz) → `exit 1` a PR-rel és a process
             parancsával; különben `exit 0`, kimenet nélkül. `--phase`: a tárgy fázisa a saját
             review-ja alatt átmegy (a bedolgozás), a másik tárgyé nem. Eredményfájl nélkül is
             zár a félbemaradt kérés (a dokumentum a levétel commitjával lekerült a ciklus
             ágáról, vagy a review-ág áll): `exit 1` az `/as-external-review-create` újrahívásával
             — ez a tárgy fázisát is megállítja.
  can-create --cycle <út> [--phase 02|03b] [--json]
             Az `as-external-review-create` belépő-feltételei (teljes folyamat, VCS, GitHub /
             GitLab, a célfázis a dokumentumok állapotából, lezárt kérdések, zöld zárókapu,
             nincs élő review, a ciklus ágán, tiszta munkafa a ciklus mappáján és a roadmapon
             kívül, a távoli ciklus-ág nem jár előrébb). Félbemaradt kérésnél `exit 0`,
             `"resume": true` — a `start` onnan folytatja.
  start      --cycle <út> [--json]
             A review-ág felépítése, folytathatóan (a `can-create` zöldje után, a ciklus
             ágán): a levétel commitja a ciklus ágán (`phase-commit.py --phase
             external-review-start`: a mappa és a roadmap függő változásai, a dokumentum
             `git rm --cached`), a ciklus ágának pusholása (csak fast-forward), a review-ág
             nyitása innen, a dokumentum `PR feldolgozás alatt`, a visszarakás commitja
             (`--phase external-review`). Félbemaradt kérésnél (a levétel commitja megvan, vagy
             a review-ág áll) onnan folytatja, második review-ágat nem nyit. JSON:
             `review_branch`, `cycle_branch`, `doc`, `phase`, `subject`, `previous`,
             `result_file`, `resumed`.
  feedback   --cycle <út> [--pr N] [--json]
             A process belépője: a PR állapota, a feldolgozatlan visszajelzések (a szerzőn
             kívüli komment, review-szöveg, sor-komment), az érvényes jóváhagyók, és a
             következő lépés (`action`): `interview` · `incorporate` · `close` · `wait` ·
             `reject`.
  close      --cycle <út> [--pr N] [--override "<ki>, <miért>"] [--json]
             A kör lezárása: nyitott PR-t érvényes jóváhagyással beolvaszt a szolgáltatónál,
             átvált a ciklus ágára, lehúzza, az eredményfájl `Elfogadva` (egy záró körrel: nincs
             több kérdés), a review-ág törlődik. A fázis lezárása (státusz, bélyeg, commit) a
             skillé. Előtte a változás-őr: a review-ág saját, nem-merge commitjai az első szülő
             mentén, a levétel commitjától (nyitott PR-nél a ciklus ágán túl) — a dokumentumon,
             az eredményfájlon, a review-pontok kimenetén és a két generált fájlon kívüli fájl,
             amelynek tartalma a levétel óta eltér (nyitott PR-nél a review-ág fejénél,
             beolvasztottnál a ciklus ágán) → `exit 1`, beolvasztás / lezárás nélkül, a
             teendővel; a review-ág feje `origin/<review-ág>`, vagy a PR fej-commitja (ha kell,
             `pull/<N>/head` / `merge-requests/<N>/head`) — ha sehogy sem érhető el, `exit 2`.
  reject     --cycle <út> [--pr N] [--json]
             Beolvasztás nélkül lezárt PR: a ciklus ágára hozza a piszkozatot és az
             eredményfájlt (`Elutasítva`), a dokumentum `Piszkozat`, a review-ág törlődik. A
             commit a skillé (`phase-commit.py --phase external-review-reject`).
  can-close  --cycle <út> --phase 02|03b
             A `phase-commit.py` hívja a `02` / `03b` záró commitja előtt: eredményfájl nélkül
             `exit 0`; különben zöld, ha az eredményfájl `Elfogadva` (vagy érvényes
             felülbírálás) és nincs nyitott tétele, a `HEAD` a ciklus ága, a PR beolvasztva és
             elfogadva, a beolvasztó commit a `HEAD` őse. Elutasított, lezárt kör után a fázis
             a szokásos módon zárhat.

A szolgáltató: GitHub `gh pr view --json …` + `gh api …/pulls/<n>/reviews|comments`; GitLab
`glab api projects/:id/merge_requests/<iid>` (+ `/approvals`, `/notes`, a botok szűréséhez `users/<id>`).
Csak ember szava számít: bot (GitLab Duo, GitHub app, projekt- / csoport-token) megjegyzése, jóváhagyása
és beolvasztása nem visszajelzés és nem elfogadás — a `feedback` csak megszámolja (`ignored_bots`).

Kilépő kódok: 0 = rendben · 1 = megállás, okkal és a paranccsal · 2 = a mérés nem futott le
(a szolgáltató nem érhető el, hibás eredményfájl, idegen PR, hiányzó argumentum).
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from lang_keys import commands, doc, fld, sec, st, ui  # noqa: E402
from cycle_ids import fmt, is_quick_flow, parse  # noqa: E402
from doc_parsers import bound_field_value  # noqa: E402

HERE = Path(__file__).resolve().parent
PY = sys.executable or "python3"
PHASES = ("02", "03b")
# the planning skills' phases → the review's target phase (the plan is reviewed as a whole, at the end of `03b`)
TARGET = {"02": "02", "03a": "03b", "03b": "03b"}
SUBJECT = {"02": "spec", "03b": "plan"}
DOC = {"02": "spec.md", "03b": "plan.md"}
QUESTIONS = {"02": "spec-questions.md", "03b": "plan-questions.md"}
GATE_FLAGS = {"02": ("--paths-only", "--temp-only"), "03b": ("--plan-code-only", "--plan-only")}
STAMP = {"02": "f_gate", "03b": "f_gate"}
SKILL = {"02": "/as-write-spec", "03b": "/as-write-test-plan"}
EXTRACT_RE = re.compile(r"^(spec|plan)-pr-result-(\d+)\.md$")
ITEM_RE = re.compile(r"^\s*- \[([ xX])\]\s+(R\d+)\b", re.MULTILINE)
REVIEW_SUFFIX_RE = re.compile(r"--review-(02|03b)$")
# what may change on the review branch besides the document: the same list as `phase-commit.py`'s
REVIEW_POINT_DIRS = {"02": ("plugins/spec_review/",), "03b": ("plugins/plan_code_review/", "plugins/plan_test_review/")}
GENERATED = ("cycle-status.md", "ale-spec.version")
STATES = ("er_waiting", "er_changes_requested", "er_rejected", "er_accepted", "er_accepted_override")
LIVE = ("er_waiting", "er_changes_requested")
DOC_STATES = ("draft", "open_questions", "under_review", "ready_for_plan", "ready_for_test_plan",
              "ready_for_tasks", "ready_for_implement", "ready_for_validate", "done")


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


def must_git(root, *args):
    r = run(["git", *args], cwd=root)
    if r is None or r.returncode != 0:
        raise Stop(1, ui("erc_step_failed", step="git " + " ".join(args),
                         error=((r.stderr if r else "") or "").strip()[-300:]))
    return r.stdout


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


# a bot's comment and approval do not count — only a person's (GitLab Duo, GitHub apps, project / group tokens)
BOT_NAME_RE = re.compile(r"(\[bot\]$|^gitlab-?duo|^duo-?code-?review|^project_\d+_bot|^group_\d+_bot|[_-]bot$|^bot[_-])",
                         re.IGNORECASE)


def is_bot(obj, name):
    """A bot by the provider's marker (`bot`, `is_bot`, `type: Bot`) or by its name."""
    if isinstance(obj, dict) and (obj.get("bot") is True or obj.get("is_bot") is True
                                  or str(obj.get("type") or "").lower() == "bot"):
        return True
    return bool(name and BOT_NAME_RE.search(name))


def gitlab_bots(root, authors):
    """The GitLab users among `authors` ({username: id}) that are bots: the note's author object has no `bot`
    field, the user's REST object does (`GET /users/:id`); unreachable → judged by the name only."""
    out = set()
    for who, uid in authors.items():
        if is_bot(None, who):
            out.add(who)
            continue
        if uid is None:
            continue
        r = run(["glab", "api", f"users/{uid}"], cwd=root)
        try:
            if r is not None and r.returncode == 0 and is_bot(json.loads(r.stdout or "null"), who):
                out.add(who)
        except ValueError:
            pass
    return out


def fetch_github(root, n):
    pr = provider_json(root, ["gh", "pr", "view", str(n), "--json",
                              "number,state,author,mergedBy,comments,url,baseRefName,"
                              "headRefName,headRefOid,mergeCommit"])
    author = _login(pr.get("author"))
    head_sha = pr.get("headRefOid")
    feedback, latest, bots = [], {}, {}
    reviews = provider_json(root, ["gh", "api", f"repos/{{owner}}/{{repo}}/pulls/{n}/reviews"])
    for rv in reviews if isinstance(reviews, list) else []:
        who = _login(rv.get("user"))
        state = (rv.get("state") or "").upper()
        if not who or who == author:
            continue
        if is_bot(rv.get("user"), who):
            bots[who] = bots.get(who, 0) + 1
            continue
        if state in ("APPROVED", "CHANGES_REQUESTED", "DISMISSED"):
            latest[who] = (state, rv.get("commit_id"))
        if (rv.get("body") or "").strip():
            feedback.append({"id": str(rv.get("id")), "author": who, "kind": "review",
                             "state": state, "path": None, "line": None, "body": rv.get("body")})
    for c in pr.get("comments") or []:
        who = _login(c.get("author"))
        if who and who != author and is_bot(c.get("author"), who):
            bots[who] = bots.get(who, 0) + 1
            continue
        if who and who != author and (c.get("body") or "").strip():
            feedback.append({"id": str(c.get("id")), "author": who, "kind": "comment",
                             "path": None, "line": None, "body": c.get("body")})
    inline = provider_json(root, ["gh", "api", f"repos/{{owner}}/{{repo}}/pulls/{n}/comments"])
    for c in inline if isinstance(inline, list) else []:
        who = _login(c.get("user"))
        if who and who != author and is_bot(c.get("user"), who):
            bots[who] = bots.get(who, 0) + 1
            continue
        if who and who != author and (c.get("body") or "").strip():
            feedback.append({"id": str(c.get("id")), "author": who, "kind": "inline",
                             "path": c.get("path"), "line": c.get("line") or c.get("original_line"),
                             "body": c.get("body")})
    state = (pr.get("state") or "").upper()
    approvers = sorted(w for w, (s, _) in latest.items() if s == "APPROVED")
    return {"number": n, "url": pr.get("url"), "state": {"OPEN": "open", "MERGED": "merged"}.get(state, "closed"),
            "author": author, "merged_by": _login(pr.get("mergedBy")), "approvers": approvers,
            # a jóváhagyás csak a review-ág utolsó commitjára érvényes
            "approvers_valid": sorted(w for w, (s, sha) in latest.items() if s == "APPROVED" and sha == head_sha),
            "base": pr.get("baseRefName"), "head": pr.get("headRefName"), "head_sha": head_sha,
            "merge_sha": (pr.get("mergeCommit") or {}).get("oid"), "feedback": feedback, "bots": bots}


def fetch_gitlab(root, n):
    mr = provider_json(root, ["glab", "api", f"projects/:id/merge_requests/{n}"])
    author = _login(mr.get("author"), "username")
    merger = _login(mr.get("merge_user"), "username") or _login(mr.get("merged_by"), "username")
    approvals = provider_json(root, ["glab", "api", f"projects/:id/merge_requests/{n}/approvals"])
    approved = [a.get("user") or {} for a in (approvals or {}).get("approved_by") or []]
    notes = provider_json(root, ["glab", "api", "--paginate",
                                 f"projects/:id/merge_requests/{n}/notes?per_page=100"])
    people = {}
    for u in approved + [x.get("author") or {} for x in (notes if isinstance(notes, list) else [])
                         if not x.get("system")]:
        who = _login(u, "username")
        if who and who != author and who not in people:
            people[who] = None if is_bot(u, who) and not u.get("id") else u.get("id")
    bot_names = gitlab_bots(root, people)
    approvers = sorted({_login(u, "username") for u in approved
                        if _login(u, "username") not in (None, author) and _login(u, "username") not in bot_names})
    feedback, last_push, approved_at, bots = [], -1, {}, {}
    for note in notes if isinstance(notes, list) else []:
        who = _login(note.get("author"), "username")
        body = (note.get("body") or "").strip()
        try:
            nid = int(note.get("id"))
        except (TypeError, ValueError):
            nid = -1
        if note.get("system"):
            # a GitLab rendszer-jegyzetei: a push („added N commit…”) és a jóváhagyás sorrendje
            if body.startswith("added ") and "commit" in body:
                last_push = max(last_push, nid)
            elif body.startswith("approved this merge request") and who:
                approved_at[who] = max(approved_at.get(who, -1), nid)
            continue
        if not who or who == author or not body:
            continue
        if who in bot_names:
            bots[who] = bots.get(who, 0) + 1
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
            "approvers_valid": sorted(w for w in approvers if approved_at.get(w, -1) > last_push),
            "base": mr.get("target_branch"), "head": mr.get("source_branch"), "head_sha": mr.get("sha"),
            "merge_sha": merge_sha, "feedback": feedback, "bots": bots}


def provider_of(conventions):
    value, err = bound_field_value("provider", conventions)
    return (value or "").strip(), err


def supported(conventions):
    value, err = provider_of(conventions)
    if value not in ("GitHub", "GitLab"):
        raise Stop(1, ui("erc_cc_provider", provider=value or (err or "—")))
    return value


def fetch(root, conventions, n):
    value = supported(conventions)
    return fetch_github(root, n) if value == "GitHub" else fetch_gitlab(root, n)


def merge_at_provider(root, conventions, n):
    argv = (["gh", "pr", "merge", str(n), "--merge"] if supported(conventions) == "GitHub"
            else ["glab", "mr", "merge", str(n), "--yes"])
    r = run(argv, cwd=root, timeout=300)
    if r is None:
        raise Stop(2, ui("erc_provider_missing", tool=argv[0]))
    if r.returncode != 0:
        raise Stop(1, ui("erc_close_merge_failed", pr=n, cmd=" ".join(argv),
                         error=((r.stderr or r.stdout or "").strip().splitlines() or ["?"])[-1][-300:]))


def accepted_by(pr):
    """Who accepted the review: the valid approvers, or the merger if it is not the author."""
    who = list(pr["approvers_valid"])
    if pr["state"] == "merged" and pr["merged_by"] and pr["merged_by"] != pr["author"] and pr["merged_by"] not in who \
            and not is_bot(None, pr["merged_by"]):
        who.append(pr["merged_by"])
    return who


# ── az eredményfájl ─────────────────────────────────────────────────────────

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
    """Egy eredményfájl; a `text` / `shown` egy másik ágon álló példányé (`<ág>:<út>`)."""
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
    if status is None or phase not in PHASES or not branch.endswith("--review-" + phase):
        raise Stop(2, ui("erc_bad_extract", path=shown or path.as_posix(), v1=fld("f_status"),
                         v2=fld("f_er_phase"), v3=fld("f_er_branch")))
    processed = set()
    for p in _field_re("f_er_processed").finditer(text):
        processed |= {t.strip() for t in re.findall(r"`([^`]+)`", p.group(1))}
    items = ITEM_RE.findall(text)
    return {"path": path, "shown": shown or path.as_posix(), "name": path.name, "pr": int(m.group(2)),
            "subject": m.group(1), "elsewhere": shown is not None,
            "status": status, "override": override, "phase": phase, "branch": branch,
            "cycle_branch": branch[: -len("--review-" + phase)], "url": url.group(0).rstrip(")") if url else None,
            "commit": field("f_er_commit").strip("`").strip(), "processed": processed,
            "open": [i for mark, i in items if mark == " "], "items": [i for _, i in items],
            "rounds": len(re.findall(r"^## " + re.escape(sec("round")) + r"\s+\d+", text, re.MULTILINE))}


def _rel(root, path):
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.as_posix()


def extracts(cycle, phase=None, root=None):
    """A ciklus eredményfájljai: a munkafáé, és — ha a `HEAD` nem az — a ciklus review-ágain
    (helyi, majd távoli) állók is: a fájl a review-ágon születik, a ciklus ágán állva sem tűnhet el
    az élő review. Ugyanaz a fájlnév → a munkafa példánya."""
    found = {}
    if cycle.is_dir():
        for p in sorted(cycle.iterdir()):
            if EXTRACT_RE.match(p.name):
                found[p.name] = read_extract(p)
    if root is not None:
        head = git(root, "symbolic-ref", "--quiet", "--short", "HEAD") or ""
        base = REVIEW_SUFFIX_RE.sub("", head)
        rel = _rel(root, cycle)
        for ph in ([phase] if phase else PHASES):
            branch = f"{base}--review-{ph}"
            if not base or branch == head:
                continue
            ref = next((r for r in (f"refs/heads/{branch}", f"refs/remotes/origin/{branch}")
                        if git(root, "rev-parse", "--verify", "--quiet", r)), None)
            if ref is None:
                continue
            for name in (git(root, "ls-tree", "--name-only", ref, rel + "/") or "").splitlines():
                name = Path(name).name
                if EXTRACT_RE.match(name) and name not in found:
                    text = git(root, "show", f"{ref}:{rel}/{name}")
                    if text is not None:
                        found[name] = read_extract(cycle / name, text=text + "\n", shown=f"{branch}:{rel}/{name}")
    out = [x for x in found.values() if phase is None or x["phase"] == phase]
    return sorted(out, key=lambda x: x["pr"])


def closed_ok(x):
    return x["status"] in ("er_accepted", "er_accepted_override", "er_rejected") and not x["open"]


def phase_review(cycle, phase, pr=None, root=None):
    """A fázis eredményfájljai és az érvényes (legutolsó, vagy a `--pr` szerinti)."""
    files = extracts(cycle, phase, root)
    if pr is not None:
        hit = [x for x in files if x["pr"] == pr]
        if not hit:
            raise Stop(2, ui("erc_foreign_pr", pr=pr, cycle=cycle.as_posix()))
        return files, hit[0]
    return files, (files[-1] if files else None)


def live_review(cycle, root=None):
    """The cycle's live review (Waiting / Changes requested): the latest result file per phase, or None."""
    latest = {}
    for x in extracts(cycle, None, root):
        latest[x["phase"]] = x
    live = [x for x in latest.values() if x["status"] in LIVE]
    return live[-1] if live else None


def open_review(cycle, pr=None, root=None):
    """`--phase` nélkül: a ciklus review-ja, amelyről szó van (a `--pr`, vagy a fázisonként
    legutolsó, még nem lezárt)."""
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


def set_field(path, key, value):
    text = path.read_text(encoding="utf-8")
    new, n = _field_re(key).subn(lambda m: f"**{fld(key)}:** {value}", text, count=1)
    if not n:
        raise Stop(2, ui("erc_bad_extract", path=path.as_posix(), v1=fld(key), v2="", v3=""))
    path.write_text(new, encoding="utf-8")


def set_doc_status(path, key):
    """The document's `Status` line (the first in its header) → the status `key`."""
    text = path.read_text(encoding="utf-8")
    rx = re.compile(r"^(\*\*" + re.escape(fld("f_status")) + r":\*\*[ \t]*).*$", re.MULTILINE)
    new, n = rx.subn(lambda m: m.group(1) + f"`{st(key)}`", text, count=1)
    if n:
        path.write_text(new, encoding="utf-8")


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


def target_phase(cycle, root=None):
    """(célfázis, None) vagy (None, az elutasítás oka). A terv csak egészben megy review-ra: a
    kód-terv kész (a bélyege PASS), és a `03b` a végén tart (a zárókapuja dönt). A ciklus ágán review
    alatt hiányzó dokumentum (a levétel commitja óta) élő review, nem „nincs piszkozat”."""
    for ph in PHASES:
        if not (cycle / DOC[ph]).exists() and removed_on(root, cycle, ph, "HEAD"):
            return None, ui("erc_cc_removed", doc=(cycle / DOC[ph]).as_posix(),
                            branch=f"{REVIEW_SUFFIX_RE.sub('', head_branch(root))}--review-{ph}",
                            cmd=commands("/as-external-review-create"))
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
    if plan_state in ("ready_for_test_plan", "under_review") or code_gate_passed(plan):
        return "03b", None
    return None, ui("erc_cc_plan_incomplete")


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


def process_cmd(pr):
    return commands(f"/as-external-review-process pr: {pr}")


def dirty(root):
    r = run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=root)
    text = r.stdout if r is not None and r.returncode == 0 else ""
    return sorted({ln[3:].split(" -> ")[-1].strip('"') for ln in text.splitlines() if ln.strip()})


# ── the removal of the document from the cycle branch ───────────────────────

def head_branch(root):
    return (git(root, "symbolic-ref", "--quiet", "--short", "HEAD") or "") if root else ""


def cycle_ref(root, base):
    """The cycle branch's ref: the local branch, or its remote-tracking ref, or None."""
    return next((r for r in (f"refs/heads/{base}", f"refs/remotes/origin/{base}")
                 if git(root, "rev-parse", "--verify", "--quiet", r)), None)


def start_commit(root, ref, cycle, phase):
    """The last removal commit (`cycle-NN: <phase>-review-start`) in `ref`'s history, or None."""
    num = parse(cycle.name)
    if not num or not ref:
        return None
    return git(root, "log", "-1", "--format=%H", "-E",
               f"--grep=^cycle-{fmt(num)}: {phase}-review-start( |$)", ref) or None


def removed_on(root, cycle, phase, ref):
    """The removal commit if the document is off `ref` because of it: the last removal commit in its history, the
    document not in `ref`'s tree, and no later commit touched it; otherwise None."""
    if root is None or not ref:
        return None
    sha = start_commit(root, ref, cycle, phase)
    if not sha:
        return None
    rel = f"{_rel(root, cycle)}/{DOC[phase]}"
    if git(root, "cat-file", "-e", f"{ref}:{rel}") is not None:
        return None
    if git(root, "log", "-1", "--format=%H", f"{sha}..{ref}", "--", rel):
        return None
    return sha


def half_created(root, cycle):
    """A review whose document is off the cycle branch by its removal commit (`start`) — without a live result file
    it is a request that stopped halfway (the review branch may already stand). The removal is always committed on
    the cycle branch before the review branch opens, and the merge or the rejection brings the document back.
    → (phase, review branch) or None."""
    head = head_branch(root)
    if not head:
        return None
    base = REVIEW_SUFFIX_RE.sub("", head)
    ref = cycle_ref(root, base)
    for ph in PHASES:
        if removed_on(root, cycle, ph, ref):
            return ph, f"{base}--review-{ph}"
    return None


def review_allowed(rel, phase):
    """Whether a path relative to the cycle folder may change on the review branch of `phase`."""
    if rel == DOC[phase] or rel in GENERATED:
        return True
    if re.fullmatch(re.escape(SUBJECT[phase]) + r"-pr-result-\d+\.md", rel):
        return True
    return any(rel.startswith(d) for d in REVIEW_POINT_DIRS[phase])


# ── status / lock ───────────────────────────────────────────────────────────

def status(args, root, cycle):
    phase = TARGET[args.phase] if args.phase else open_review(cycle, args.pr, root)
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
    if closed_ok(x):        # egy korábbi eredményfájlban maradt nyitott tétel
        stale_file = stale[0]
        return 1, dict(info, case="stale", text=ui("erc_st_stale", file=stale_file["shown"],
                                                 items=", ".join(stale_file["open"])))
    if x["status"] == "er_rejected":     # nyitott tételek: bedolgozás a ciklus ágán
        switch = "" if head == x["cycle_branch"] else ui("erc_switch_cycle", branch=x["cycle_branch"])
        return 0, dict(info, case="rejected-items", text=ui("erc_st_rejected_items", pr=x["pr"],
                                                            items=", ".join(x["open"]), file=x["shown"],
                                                            switch=switch))
    if x["status"] in ("er_accepted", "er_accepted_override"):
        return 0, dict(info, case="accepted-items", text=ui("erc_st_close_items", items=", ".join(x["open"])))
    if x["open"]:
        go = "" if head == x["branch"] else ui("erc_switch_review", branch=x["branch"])
        return 0, dict(info, case="items", text=ui("erc_st_items", pr=x["pr"], items=", ".join(x["open"]),
                                                    file=x["shown"], branch=x["branch"], switch=go))
    return 1, dict(info, case="under-review", text=ui("erc_st_under_review", pr=x["pr"], url=url,
                                                      subject=SUBJECT[phase], clear=ui("pc_clear"),
                                                      cmd=process_cmd(x["pr"])))


def lock(args, root, cycle):
    """`--phase`: the subject's phase may run under its own review (the incorporation)."""
    own = TARGET[args.phase] if args.phase else None
    x = live_review(cycle, root)
    if x is not None and x["phase"] == own:
        return 0, None
    if x is not None:
        return 1, {"pr": x["pr"], "phase": x["phase"], "url": x["url"],
                   "text": ui("erc_lock", pr=x["pr"], url=x["url"] or "—", subject=SUBJECT[x["phase"]],
                              clear=ui("pc_clear"), cmd=process_cmd(x["pr"]))}
    half = half_created(root, cycle)
    if half is not None:
        return 1, {"phase": half[0], "text": ui("erc_lock_half", doc=(cycle / DOC[half[0]]).as_posix(),
                                               branch=half[1], cmd=commands("/as-external-review-create"))}
    for ph in PHASES:
        if ph != own and doc_state(cycle / DOC[ph]) == "under_review":
            return 1, {"phase": ph, "text": ui("erc_lock_status", doc=(cycle / DOC[ph]).as_posix(),
                                              status=st("under_review"))}
    return 0, None


# ── can-create ──────────────────────────────────────────────────────────────

def can_create(args, root, cycle):
    name = cycle.name
    if is_quick_flow(name) or (not (cycle / "plan.md").exists() and (cycle / "spec-plan.md").exists()):
        raise Stop(1, ui("erc_cc_quick_flow", cycle=cycle.as_posix()))
    if not root or is_no_vcs(args.conventions):
        raise Stop(1, ui("erc_cc_no_vcs"))
    supported(args.conventions)
    live = live_review(cycle, root)
    if live is not None:
        raise Stop(1, ui("erc_cc_open_review", pr=live["pr"], url=live["url"] or "—", cmd=process_cmd(live["pr"])))
    half = half_created(root, cycle)
    if half is not None:
        base = REVIEW_SUFFIX_RE.sub("", head_branch(root))
        return 0, {"phase": half[0], "subject": SUBJECT[half[0]], "doc": (cycle / DOC[half[0]]).as_posix(),
                   "cycle_branch": base, "review_branch": half[1], "resume": True,
                   "under_review": st("under_review"), "text": ui("erc_cc_resume", branch=half[1])}
    phase, why = target_phase(cycle, root)
    if why:
        raise Stop(1, why)
    if args.phase and TARGET[args.phase] != phase:
        raise Stop(1, ui("erc_cc_phase_mismatch", asked=args.phase, phase=phase))
    open_q = open_questions(cycle, phase)
    if open_q:
        raise Stop(1, ui("erc_cc_open_questions", phase=phase, ids=", ".join(open_q[:10])))
    gate = HERE / "analyze-gate-check.py"
    shown = _rel(root, gate) if root else gate.as_posix()
    for flag in GATE_FLAGS[phase]:
        r = run([PY, str(gate), cycle.as_posix(), flag, "--conventions", str(args.conventions)], cwd=root)
        if r is None or r.returncode != 0:
            raise Stop(1, ui("erc_cc_gate", phase=phase, flag=flag,
                             cmd=f"python3 {shown} {cycle.as_posix()} {flag}"))
    files, last = phase_review(cycle, phase, root=root)
    previous = None
    if last is not None:
        if last["open"]:
            raise Stop(1, ui("erc_cc_open_items", file=last["shown"], items=", ".join(last["open"]),
                             skill=commands(SKILL[phase])))
        previous = {"file": last["name"], "status": st(last["status"])}
    head = git(root, "symbolic-ref", "--quiet", "--short", "HEAD") or ""
    if not head or name not in head or REVIEW_SUFFIX_RE.search(head):
        raise Stop(1, ui("erc_cc_branch", head=head or "—", cycle=name))
    cycle_branch = head
    # the branch switch takes the working tree along, and the draft's commit takes only the cycle's folder and
    # the roadmap: any other uncommitted change would wander onto the review branch, outside the review
    own = _rel(root, cycle).rstrip("/") + "/"
    stray = [p for p in dirty(root) if p != "specs/roadmap.md" and not p.startswith(own)]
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
        if run(["git", "merge-base", "--is-ancestor", f"origin/{cycle_branch}", cycle_branch],
               cwd=root).returncode != 0:
            raise Stop(1, ui("erc_cc_remote_ahead", branch=cycle_branch))
    return 0, {"phase": phase, "subject": SUBJECT[phase], "doc": (cycle / DOC[phase]).as_posix(),
               "result_file": (cycle / f"{SUBJECT[phase]}-pr-result-<N>.md").as_posix(),
               "cycle_branch": cycle_branch, "review_branch": review, "previous": previous,
               "remote_has_cycle_branch": pushed, "under_review": st("under_review"), "resume": False,
               "text": ui("erc_cc_ok", phase=phase, subject=SUBJECT[phase], branch=review, base=cycle_branch)}


# ── start — the review branch, resumable ────────────────────────────────────

def _phase_commit(root, args, cycle, phase, which):
    r = run([PY, str(HERE / "phase-commit.py"), "--phase", which, "--review-of", phase, "--cycle", _rel(root, cycle),
             "--conventions", str(args.conventions)], cwd=root)
    if r is None or r.returncode != 0:
        out = "\n".join(x for x in (((r.stdout if r else "") or "").strip(), ((r.stderr if r else "") or "").strip())
                        if x)
        raise Stop(1, ui("erc_start_commit_failed", phase=which, output=out[-1500:] or "—"))


def start(args, root, cycle):
    """The order (the removal BEFORE the review branch opens — otherwise the common ancestor still holds the document
    and the PR shows only the change): 1. the removal's commit on the cycle branch; 2. its push; 3. the review branch
    from here; 4. the document `under_review` and its commit on the review branch. Each step is skipped when it is
    already done, so an interrupted request goes on from where it stopped."""
    if not root or is_no_vcs(args.conventions):
        raise Stop(1, ui("erc_cc_no_vcs"))
    half = half_created(root, cycle)
    resumed = half is not None
    if not resumed:
        code, data = can_create(args, root, cycle)
        phase = data["phase"]
        _phase_commit(root, args, cycle, phase, "external-review-start")
    else:
        phase = half[0]
    head = head_branch(root)
    base = REVIEW_SUFFIX_RE.sub("", head)
    review = f"{base}--review-{phase}"
    doc = cycle / DOC[phase]
    rel = f"{_rel(root, cycle)}/{DOC[phase]}"
    if head != review:
        if head != base:
            raise Stop(1, ui("erc_cc_branch", head=head or "—", cycle=cycle.name))
        r = run(["git", "push", "--quiet", "origin", base], cwd=root)
        if r is None or r.returncode != 0:
            raise Stop(1, ui("erc_start_push_failed", branch=base,
                             error=((r.stderr if r else "") or "").strip()[-300:]))
        # the document is untracked here; a review branch that already carries it would refuse the switch —
        # the working tree's copy (the newer one) is put back after it
        draft = doc.read_text(encoding="utf-8") if doc.is_file() else None
        ref = _review_ref(root, review)
        if ref is not None and draft is not None and git(root, "cat-file", "-e", f"{ref}:{rel}") is not None:
            doc.unlink()
        if ref == f"refs/heads/{review}":
            must_git(root, "switch", "--quiet", review)
        elif ref is not None:
            must_git(root, "switch", "--quiet", "-c", review, "--track", f"origin/{review}")
        else:
            must_git(root, "switch", "--quiet", "-c", review)
        if draft is not None:
            doc.write_text(draft, encoding="utf-8")
    if not doc.is_file():
        raise Stop(1, ui("erc_start_no_doc", doc=doc.as_posix(), branch=review))
    committed = (git(root, "cat-file", "-e", f"HEAD:{rel}") is not None and doc_state(doc) == "under_review"
                 and not git(root, "status", "--porcelain", "--", rel))
    if not committed:
        set_doc_status(doc, "under_review")
        if doc_state(doc) != "under_review":
            raise Stop(2, ui("erc_bad_extract", path=doc.as_posix(), v1=fld("f_status"), v2="", v3=""))
        _phase_commit(root, args, cycle, phase, "external-review")
    _files, last = phase_review(cycle, phase, root=root)
    previous = ({"file": last["name"], "status": st(last["status"])}
                if last is not None and closed_ok(last) else None)
    return 0, {"phase": phase, "subject": SUBJECT[phase], "doc": doc.as_posix(), "cycle_branch": base,
               "review_branch": review, "previous": previous, "resumed": resumed,
               "result_file": (cycle / f"{SUBJECT[phase]}-pr-result-<N>.md").as_posix(),
               "under_review": st("under_review"),
               "text": ui("erc_start_ok", doc=doc.as_posix(), base=base, branch=review, status=st("under_review"))}


# ── feedback (a process belépője) ───────────────────────────────────────────

def feedback(args, root, cycle):
    supported(args.conventions)
    phase = open_review(cycle, args.pr, root)
    files, x = phase_review(cycle, phase, args.pr, root)
    pr = fetch(root, args.conventions, x["pr"])
    new = [f for f in pr["feedback"] if f["id"] not in x["processed"]]
    approved = [w for w in pr["approvers_valid"] if w != pr["author"]]
    if pr["state"] == "closed":
        action = "interview" if new else "reject"
    elif new:
        action = "interview"
    elif x["open"]:
        action = "incorporate"
    elif pr["state"] == "merged" or approved:
        action = "close"
    else:
        action = "wait"
    data = {"phase": phase, "subject": SUBJECT[phase], "pr": x["pr"], "url": x["url"] or pr["url"],
            "file": x["shown"], "review_branch": x["branch"], "cycle_branch": x["cycle_branch"],
            "pr_state": pr["state"], "author": pr["author"], "approved_by": approved,
            "approved_earlier": [w for w in pr["approvers"] if w not in approved],
            "merged_by": pr["merged_by"], "head_sha": pr["head_sha"], "open_items": x["open"],
            "round": x["rounds"] + 1, "next_item": f"R{len(x['items']) + 1:02d}", "feedback": new,
            "ignored_bots": pr.get("bots") or {}, "action": action}
    lines = [ui("erc_fb_head", pr=x["pr"], state=pr["state"], n=len(new))]
    if pr.get("bots"):
        lines.append(ui("erc_fb_bots", bots=", ".join(f"{w} ({c})" for w, c in sorted(pr["bots"].items()))))
    for f in new:
        where = f"{f['path']}:{f['line']}" if f["path"] else "—"
        lines.append(f"- `{f['id']}` {f['author']} ({f['kind']}, {where}): {(f['body'] or '').strip()[:400]}")
    url = data["url"] or f"#{x['pr']}"
    tail = {"interview": ui("erc_fb_interview"),
            "incorporate": ui("erc_fb_incorporate", items=", ".join(x["open"]), branch=x["branch"],
                              clear=ui("pc_clear"), skill=commands(SKILL[phase])),
            "close": ui("erc_fb_close"),
            "wait": ui("erc_fb_wait", pr=x["pr"], url=url,
                       earlier=(ui("erc_fb_wait_stale", who=", ".join(data["approved_earlier"]))
                                if data["approved_earlier"] else "")),
            "reject": ui("erc_fb_reject")}[action]
    lines.append(tail)
    data["text"] = "\n".join(lines)
    return 0, data


# ── close / reject ──────────────────────────────────────────────────────────

def _review_ref(root, branch):
    return next((r for r in (f"refs/heads/{branch}", f"refs/remotes/origin/{branch}")
                 if git(root, "rev-parse", "--verify", "--quiet", r)), None)


def _to_cycle_branch(root, x):
    """Switch to the cycle branch and bring it level with its remote (fast-forward only)."""
    must_git(root, "fetch", "--quiet", "origin")
    head = git(root, "symbolic-ref", "--quiet", "--short", "HEAD") or ""
    if head != x["cycle_branch"]:
        if git(root, "rev-parse", "--verify", "--quiet", f"refs/heads/{x['cycle_branch']}"):
            must_git(root, "switch", "--quiet", x["cycle_branch"])
        else:
            must_git(root, "switch", "--quiet", "-c", x["cycle_branch"], f"origin/{x['cycle_branch']}")
    if git(root, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{x['cycle_branch']}"):
        r = run(["git", "merge", "--quiet", "--ff-only", f"origin/{x['cycle_branch']}"], cwd=root)
        if r is None or r.returncode != 0:
            raise Stop(1, ui("erc_close_not_ff", branch=x["cycle_branch"]))


def _drop_review_branch(root, branch):
    """The review branch is done: deleted locally and on the remote (a failure is only reported)."""
    gone = []
    if git(root, "rev-parse", "--verify", "--quiet", f"refs/heads/{branch}"):
        if run(["git", "branch", "-D", branch], cwd=root).returncode == 0:
            gone.append(branch)
    if git(root, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{branch}"):
        r = run(["git", "push", "--quiet", "origin", "--delete", branch], cwd=root)
        if r is not None and r.returncode == 0:
            gone.append(f"origin/{branch}")
    return gone


def _have(root, sha):
    return bool(sha) and git(root, "cat-file", "-e", f"{sha}^{{commit}}") is not None


def review_head(root, conventions, x, pr):
    """The review branch's head: `origin/<review branch>`, or — the provider deleted it — the PR's head commit,
    fetched from `pull/<N>/head` (GitLab: `merge-requests/<N>/head`) if it is not here; None if neither works."""
    sha = git(root, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{x['branch']}")
    if sha:
        return sha
    sha = pr.get("head_sha")
    if not sha:
        return None
    if not _have(root, sha):
        refspec = (f"pull/{x['pr']}/head" if supported(conventions) == "GitHub"
                   else f"merge-requests/{x['pr']}/head")
        run(["git", "fetch", "--quiet", "origin", refspec], cwd=root)
    return sha if _have(root, sha) else None


def review_guard(root, conventions, cycle, x, pr):
    """The change guard of `close`: the review branch's own, non-merge commits along the first parent, from the
    removal commit (an open PR: beyond the cycle branch too) — merge commit, squash, fast-forward and rebase all
    measure the same, and the cycle branch pulled into the review branch is not counted. A file outside the
    document, the result file, the review points' output and the two generated files is foreign when its content
    differs from the removal's (an open PR: at the review branch's head; a merged one: on the cycle branch), so
    restoring it lets the next `close` through. The measurement is git's, not the provider API's."""
    phase = x["phase"]
    must_git(root, "fetch", "--quiet", "origin")
    head = review_head(root, conventions, x, pr)
    if head is None:
        raise Stop(2, ui("erc_guard_no_head", pr=x["pr"], branch=x["branch"]))
    start_sha = start_commit(root, head, cycle, phase)
    rng = [head]
    if start_sha:
        rng.append("^" + start_sha)
    if pr["state"] == "open":
        if git(root, "rev-parse", "--verify", "--quiet", f"refs/remotes/origin/{x['cycle_branch']}"):
            rng.append(f"^origin/{x['cycle_branch']}")
    elif not start_sha:
        raise Stop(2, ui("erc_guard_no_start", pr=x["pr"], tag=f"{phase}-review-start"))
    names = git(root, "log", "--first-parent", "--no-merges", "--format=", "--name-only", *rng)
    if names is None:
        raise Stop(2, ui("erc_step_failed", step="git log", error="—"))
    own = _rel(root, cycle).rstrip("/") + "/"
    after = head if pr["state"] == "open" else f"origin/{x['cycle_branch']}"
    before = start_sha or git(root, "merge-base", head, f"origin/{x['cycle_branch']}")
    foreign = []
    for name in sorted({n for n in names.splitlines() if n.strip()}):
        if name.startswith(own) and review_allowed(name[len(own):], phase):
            continue
        if before and run(["git", "diff", "--quiet", before, after, "--", name], cwd=root).returncode == 0:
            continue                    # restored since: no net change
        foreign.append(name)
    if foreign:
        key = "erc_guard_open" if pr["state"] == "open" else "erc_guard_merged"
        raise Stop(1, ui(key, pr=x["pr"], doc=(cycle / DOC[phase]).as_posix(),
                         files="\n".join(f"  - {f}" for f in foreign[:20]) + ("\n  - …" if len(foreign) > 20 else ""),
                         branch=x["branch"] if pr["state"] == "open" else x["cycle_branch"],
                         sha=(before or "—")[:12]))


def _round_head(x, pr_state):
    today = datetime.date.today().isoformat()
    return (f"\n## {sec('round')} {x['rounds'] + 1} — {today}\n\n"
            f"**{fld('f_er_pr_state')}:** {pr_state}\n**{fld('f_er_processed')}:** —\n\n")


def close(args, root, cycle):
    supported(args.conventions)
    phase = open_review(cycle, args.pr, root)
    _files, x = phase_review(cycle, phase, args.pr, root)
    if x["status"] not in LIVE:
        raise Stop(1, ui("erc_close_not_live", file=x["shown"], status=st(x["status"])))
    if x["open"]:
        raise Stop(1, ui("erc_cl_open_items", file=x["shown"], items=", ".join(x["open"])))
    pr = fetch(root, args.conventions, x["pr"])
    if [f for f in pr["feedback"] if f["id"] not in x["processed"]]:
        raise Stop(1, ui("erc_close_new_feedback", pr=x["pr"], cmd=process_cmd(x["pr"])))
    if pr["state"] == "closed":
        raise Stop(1, ui("erc_close_closed", pr=x["pr"]))
    stray = dirty(root)
    if stray:
        raise Stop(1, ui("erc_close_dirty", files=", ".join(f"`{p}`" for p in stray[:10])))
    override = None
    if args.override:
        who, _, why = args.override.partition(",")
        if not who.strip() or not why.strip():
            raise Stop(2, ui("erc_cl_override_bad", file=x["shown"], v1=st("er_accepted_override")))
        override = (who.strip(), why.strip())
    review_guard(root, args.conventions, cycle, x, pr)
    if pr["state"] == "open":
        if not pr["approvers_valid"]:
            raise Stop(1, ui("erc_close_not_approved", pr=x["pr"], url=x["url"] or "—"))
        merge_at_provider(root, args.conventions, x["pr"])
        pr = fetch(root, args.conventions, x["pr"])
        if pr["state"] != "merged":
            raise Stop(1, ui("erc_close_merge_failed", pr=x["pr"], cmd="merge", error=pr["state"]))
    who = accepted_by(pr)
    if not who and not override:
        raise Stop(1, ui("erc_st_self_merged", pr=x["pr"], url=x["url"] or "—", author=pr["author"] or "?",
                         file=x["shown"]))
    _to_cycle_branch(root, x)
    if not pr["merge_sha"] or run(["git", "merge-base", "--is-ancestor", pr["merge_sha"], "HEAD"],
                                  cwd=root).returncode != 0:
        raise Stop(1, ui("erc_cl_not_ancestor", sha=(pr["merge_sha"] or "—")[:12], branch=x["cycle_branch"]))
    path = cycle / x["name"]
    if not path.is_file():
        raise Stop(2, ui("erc_no_cycle", cycle=path.as_posix()))
    value = (f"`{st('er_accepted_override')}`: {override[0]}, {override[1]}" if override and not who
             else f"`{st('er_accepted')}`")
    set_field(path, "f_status", value)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(_round_head(x, ui("erc_round_merged", who=", ".join(who) or "—"))
                 + ui("erc_round_no_more") + "\n")
    gone = _drop_review_branch(root, x["branch"])
    return 0, {"phase": phase, "subject": SUBJECT[phase], "pr": x["pr"], "file": (cycle / x["name"]).as_posix(),
               "doc": (cycle / DOC[phase]).as_posix(), "cycle_branch": x["cycle_branch"], "accepted_by": who,
               "deleted": gone, "text": ui("erc_close_ok", pr=x["pr"], branch=x["cycle_branch"],
                                           file=(cycle / x["name"]).as_posix(), who=", ".join(who) or override[0])}


def reject(args, root, cycle):
    supported(args.conventions)
    phase = open_review(cycle, args.pr, root)
    _files, x = phase_review(cycle, phase, args.pr, root)
    pr = fetch(root, args.conventions, x["pr"])
    if pr["state"] != "closed":
        raise Stop(1, ui("erc_reject_not_closed", pr=x["pr"], state=pr["state"]))
    if [f for f in pr["feedback"] if f["id"] not in x["processed"]]:
        raise Stop(1, ui("erc_close_new_feedback", pr=x["pr"], cmd=process_cmd(x["pr"])))
    stray = dirty(root)
    if stray:
        raise Stop(1, ui("erc_close_dirty", files=", ".join(f"`{p}`" for p in stray[:10])))
    ref = _review_ref(root, x["branch"])
    if ref is None:
        raise Stop(1, ui("erc_reject_no_branch", branch=x["branch"]))
    _to_cycle_branch(root, x)
    rel = _rel(root, cycle)
    paths = [rel] + (["specs/roadmap.md"] if git(root, "cat-file", "-e", f"{ref}:specs/roadmap.md") is not None
                     else [])
    must_git(root, "checkout", ref, "--", *paths)
    must_git(root, "reset", "--quiet")        # the draft stays in the working tree, unstaged
    path = cycle / x["name"]
    set_field(path, "f_status", f"`{st('er_rejected')}`")
    set_doc_status(cycle / DOC[phase], "draft")
    gone = _drop_review_branch(root, x["branch"])
    return 0, {"phase": phase, "subject": SUBJECT[phase], "pr": x["pr"], "file": path.as_posix(),
               "doc": (cycle / DOC[phase]).as_posix(), "cycle_branch": x["cycle_branch"], "deleted": gone,
               "open_items": x["open"],
               "text": ui("erc_reject_ok", pr=x["pr"], branch=x["cycle_branch"], file=path.as_posix(),
                          doc=(cycle / DOC[phase]).as_posix())}


# ── can-close ───────────────────────────────────────────────────────────────

def can_close(args, root, cycle):
    phase = TARGET[args.phase]
    files, x = phase_review(cycle, phase, root=root)
    if x is None:
        return 0, None
    pending = [(f, f["open"]) for f in files if f["open"]]
    if pending:
        f, items = pending[-1]
        raise Stop(1, ui("erc_cl_open_items", file=f["shown"], items=", ".join(items)))
    if x["status"] == "er_rejected":
        return 0, {"pr": x["pr"], "text": ui("erc_cl_ok", pr=x["pr"], phase=phase)}
    if x["status"] not in ("er_accepted", "er_accepted_override"):
        raise Stop(1, ui("erc_cl_header", file=x["shown"], found=st(x["status"]),
                         v1=st("er_accepted"), cmd=process_cmd(x["pr"])))
    if x["status"] == "er_accepted_override" and not x["override"]:
        raise Stop(1, ui("erc_cl_override_bad", file=x["shown"], v1=st("er_accepted_override")))
    head = git(root, "symbolic-ref", "--quiet", "--short", "HEAD") or ""
    if head != x["cycle_branch"]:
        raise Stop(1, ui("erc_cl_branch", head=head or "—", branch=x["cycle_branch"]))
    pr = fetch(root, args.conventions, x["pr"])
    if pr["state"] != "merged" or not (accepted_by(pr) or x["override"]):
        raise Stop(1, ui("erc_cl_not_accepted", pr=x["pr"], url=x["url"] or "—", state=pr["state"]))
    if not pr["merge_sha"] or run(["git", "merge-base", "--is-ancestor", pr["merge_sha"], "HEAD"],
                                  cwd=root).returncode != 0:
        raise Stop(1, ui("erc_cl_not_ancestor", sha=(pr["merge_sha"] or "—")[:12], branch=x["cycle_branch"]))
    return 0, {"pr": x["pr"], "text": ui("erc_cl_ok", pr=x["pr"], phase=phase)}


# ── belépés ─────────────────────────────────────────────────────────────────

MODES = {"status": status, "lock": lock, "can-create": can_create, "start": start, "feedback": feedback,
         "close": close, "reject": reject, "can-close": can_close}


def main():
    ap = argparse.ArgumentParser(description=doc(__doc__.splitlines()[0], "erc_doc"))
    ap.add_argument("mode", choices=tuple(MODES), help=ui("erc_h_mode"))
    ap.add_argument("--cycle", required=True, help=ui("erc_h_cycle"))
    ap.add_argument("--phase", choices=("02", "03a", "03b"), help=ui("erc_h_phase"))
    ap.add_argument("--pr", type=lambda v: int(str(v).rstrip("/").split("/")[-1].lstrip("#!")), help=ui("erc_h_pr"))
    ap.add_argument("--override", help=ui("erc_h_override"))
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
    try:
        code, data = MODES[args.mode](args, root, cycle)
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
