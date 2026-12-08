"""T0/scripts — a `jira` plugin 1.1.2 (improve-list35 `L35-D6`, `L35-D7`, `L35-D12`, E8b), token
nélkül, egy állapotot tartó hamis Jira ellen: a ciklus jegyei a `cycle-sources.md`-ből, az epic
gyerekei és a hivatkozott jegyek, a `transition_map` a négy ponton, a megállás-ág, a CI és a
`check` státusz-ellenőrzése.

A hamis Jira jegyei: `AD-1` epic (gyerekei `AD-2`, `AD-3`; a workflow-jában nincs `In Sdd *`
váltás), `AD-2` és `AD-3` story (`AD-3` hivatkozik az `AD-4`-re), `AD-4` bug.
"""

import json
import urllib.parse

from .t0scripts import done, expect
from .t0plugins import _instance
from .t0plugins_notify import CYCLE, EMAIL, TOKEN, FakeServer, _project, _run, _secrets

ROUND = CYCLE + "/test-report/validate/round-01"
STATUSES = ["To Do", "In Sdd Spec", "In Sdd Impl", "In Sdd Validate", "In Human Review", "Done"]
TMAP = {"after_cycle_open": "In Sdd Spec", "before_implement": "In Sdd Impl",
        "before_validate": "In Sdd Validate", "after_create_pr": "In Human Review"}


class FakeJira:
    """Állapotot tartó hamis Jira: issue, search (Cloud `/search/jql`, datacenter `/search`),
    transitions (GET / POST — a POST a jegy státuszát átírja), project statuses."""

    def __init__(self, statuses_code=200, project_statuses=None, signed_in=True):
        self.issues = {
            "AD-1": {"type": "Epic", "status": "To Do", "summary": "Checkout epic", "parent": None, "links": []},
            "AD-2": {"type": "Story", "status": "To Do", "summary": "Cart page", "parent": "AD-1", "links": []},
            "AD-3": {"type": "Story", "status": "To Do", "summary": "Pay page", "parent": "AD-1", "links": ["AD-4"]},
            "AD-4": {"type": "Bug", "status": "To Do", "summary": "Rounding", "parent": None, "links": []},
        }
        self.statuses_code, self.signed_in = statuses_code, signed_in
        self.project_statuses = project_statuses or [
            {"name": "Story", "statuses": [{"name": n} for n in STATUSES]},
            {"name": "Bug", "statuses": [{"name": n} for n in STATUSES]},
            {"name": "Epic", "statuses": [{"name": "To Do"}, {"name": "Done"}]},
        ]
        self.srv = FakeServer(self.reply)
        self.url = self.srv.url

    def issue(self, key):
        i = self.issues[key]
        links = [{"type": {"name": "Relates"}, "outwardIssue": {"key": k}} for k in i["links"]]
        return {"key": key, "self": "x", "fields": {
            "summary": i["summary"], "status": {"name": i["status"]}, "issuetype": {"name": i["type"]},
            "issuelinks": links,
            "description": f"description of {key}\n* with {{{{GET /health}}}} and *bold*"}}

    def transitions(self, key):
        if self.issues[key]["type"] == "Epic":
            return [{"id": "91", "name": "Close", "to": {"name": "Done"}}]
        return [{"id": str(10 + n), "name": f"Go {name}", "to": {"name": name}} for n, name in enumerate(STATUSES)]

    def reply(self, m, p, h, b):
        path, _, query = p.partition("?")
        q = urllib.parse.parse_qs(query)
        parts = path.split("/")
        if path.startswith("/rest/api/2/issue/") and len(parts) == 6 and parts[5] in self.issues and m == "GET":
            return 200, self.issue(parts[5])
        if path.startswith("/rest/api/2/issue/") and path.endswith("/transitions") and parts[5] in self.issues:
            key = parts[5]
            if m == "GET":
                return 200, {"transitions": self.transitions(key)}
            tid = json.loads(b or "{}").get("transition", {}).get("id")
            for t in self.transitions(key):
                if t["id"] == tid:
                    self.issues[key]["status"] = t["to"]["name"]
                    return 204, ""
            return 400, {"errorMessages": ["bad transition"]}
        if path in ("/rest/api/2/search/jql", "/rest/api/2/search") and m == "GET":
            jql = (q.get("jql") or [""])[0]
            parent = jql.split("=")[-1].strip() if jql.startswith("parent") else None
            found = [self.issue(k) for k, i in self.issues.items() if parent and i["parent"] == parent]
            if path.endswith("/jql"):
                return 200, {"issues": found, "isLast": True}
            return 200, {"issues": found, "startAt": 0, "total": len(found)}
        if path == "/rest/api/2/myself" and m == "GET":
            return (200, {"accountId": "a1"}) if self.signed_in else (401, {"errorMessages": ["anonymous"]})
        if path == "/rest/api/2/project/AD" and m == "GET" and self.signed_in:
            return 200, {"key": "AD", "name": "Adam demo"}
        if path == "/rest/api/2/project/AD/statuses" and m == "GET":
            if self.statuses_code != 200:
                return self.statuses_code, {"errorMessages": ["no"]}
            return 200, self.project_statuses
        return 404, {"errorMessages": [f"unknown {m} {p}"]}

    def shape(self):
        return [(r["method"], r["path"].split("?")[0]) for r in self.srv.requests]

    def posts(self):
        return [r["path"] for r in self.srv.requests if r["method"] == "POST"]

    def close(self):
        self.srv.close()


def _sources(root, keys):
    rows = "\n".join(f"| {k} | Story | t | {role} |" for k, role in keys)
    text = ("# cycle 01 — sources (`cycle-sources.md`)\n\n## Jira issues\n\n| key | type | title | role |\n"
            f"|---|---|---|---|\n{rows}\n\n## Given pages\n\n| URL | title | purpose | phase |\n|---|---|---|---|\n")
    p = root / CYCLE / "cycle-sources.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def _settings(url, op, deployment="cloud", **extra):
    s = {"operation": op, "base_url": url, "deployment": deployment, "token_env": "JIRA_02_TOKEN",
         "issues_from": "cycle-sources"}
    if deployment == "cloud":
        s["user_env"] = "JIRA_02_USER"
    s.update(extra)
    return s


def _proj(ctx, name, deployment="cloud"):
    root = _project(ctx, name)
    if deployment == "cloud":
        _secrets(root, JIRA_02_USER=EMAIL, JIRA_02_TOKEN=TOKEN)
    else:
        _secrets(root, JIRA_02_TOKEN=TOKEN)
    return root


def _at(ctx, root, point, *extra, env=None):
    where = ("--round-dir", ROUND) if point == "before_validate" else ("--cycle-dir", CYCLE)
    return _run(ctx, root, "--point", point, *where, "--no-model", *extra, env=env)


def _result(root, inst):
    found = sorted(root.rglob(f"{inst}/result.json"), key=lambda p: p.stat().st_mtime)
    if not found:
        return {}, None
    return json.loads(found[-1].read_text(encoding="utf-8")), found[-1].parent


# ── read ────────────────────────────────────────────────────────────────────────

def _read_cycle_sources(ctx):
    """E8b — `read` + `issues_from: cycle-sources`: kulcslistánál pontosan a megadott jegyek
    (bejárás nélkül); egy epic-kulcsnál a gyerekei (Cloud `/search/jql`, datacenter `/search`);
    egy story-kulcsnál a hivatkozott jegyei; az `issues.json` a szerepekkel; hiányzó
    `cycle-sources.md` → `SKIPPED`, kérés nélkül."""
    problems = []
    for label, deployment, keys, search, want in (
            ("lista", "cloud", [("AD-2", "main"), ("AD-4", "given")], None, {"AD-2": "main", "AD-4": "given"}),
            ("epic cloud", "cloud", [("AD-1", "main")], "/rest/api/2/search/jql",
             {"AD-1": "main", "AD-2": "child", "AD-3": "child"}),
            ("epic datacenter", "datacenter", [("AD-1", "main")], "/rest/api/2/search",
             {"AD-1": "main", "AD-2": "child", "AD-3": "child"}),
            ("link", "cloud", [("AD-3", "main")], None, {"AD-3": "main", "AD-4": "linked"})):
        jira = FakeJira()
        try:
            root = _proj(ctx, "read-" + label.replace(" ", "-"), deployment)
            _sources(root, keys)
            _instance(root, "02-jira-read", "jira", run=[("cycle_open_sources", 10)],
                      settings=_settings(jira.url, "read", deployment))
            r = _at(ctx, root, "cycle_open_sources")
            expect(r, 0, "02-jira-read (jira, command): PASS — read", problems=problems, label=f"read {label}")
            data, out = _result(root, "02-jira-read")
            got = {}
            if out is not None and (out / "issues.json").is_file():
                got = {i["key"]: i["role"] for i in json.loads((out / "issues.json").read_text())["issues"]}
                md = (out / "issues.md").read_text(encoding="utf-8")
                if "description of " + keys[0][0] not in md:
                    problems.append(f"read {label}: az issues.md-ből hiányzik a leírás")
                if "- with `GET /health` and **bold**" not in md or "{{" in md:
                    problems.append(f"read {label}: a Jira wiki-jelölése nem lett markdown az issues.md-ben")
            if got != want:
                problems.append(f"read {label}: a jegyek {got} (várt {want})")
            searches = [p for mth, p in jira.shape() if "/search" in p]
            if search and searches != [search]:
                problems.append(f"read {label}: a keresés {searches} (várt [{search}])")
            if not search and searches:
                problems.append(f"read {label}: fölösleges keresés {searches}")
            if sorted(data.get("reports") or []) != ["issues.json", "issues.md"]:
                problems.append(f"read {label}: a reports {data.get('reports')}")
        finally:
            jira.close()
    jira = FakeJira()
    try:
        root = _proj(ctx, "read-missing")
        _instance(root, "02-jira-read", "jira", run=[("cycle_open_sources", 10)], settings=_settings(jira.url, "read"))
        r = _at(ctx, root, "cycle_open_sources")
        expect(r, 0, "SKIPPED — no specs/cycle-01-x/cycle-sources.md", problems=problems, label="nincs cycle-sources")
        if jira.srv.requests:
            problems.append("nincs cycle-sources: a plugin hívta a Jirát")
    finally:
        jira.close()
    return done(ctx, problems)


# ── transition ──────────────────────────────────────────────────────────────────

def _transition_map(ctx):
    """E8b — `transition_map` a négy ponton a ciklus minden jegyén: a story-k lépnek, a már
    célstátuszban álló jegy nem kap POST-ot és nem kerül a `warnings`-ba, az epic hiányzó
    váltása `warnings` sor okkal (a példány `PASS`); `after_create_pr --stopped` → `SKIPPED`,
    nincs POST; egy sorral a léptetés is bejárja az epic gyerekeit; ha egy jegy sem lépett → `SKIPPED`."""
    problems = []
    jira = FakeJira()
    try:
        root = _proj(ctx, "tmap")
        _sources(root, [("AD-1", "main"), ("AD-2", "child"), ("AD-3", "child")])
        jira.issues["AD-3"]["status"] = "In Sdd Spec"
        _instance(root, "03-jira-move", "jira",
                  run=[(p, 10) for p in TMAP], settings=_settings(jira.url, "transition", transition_map=TMAP,
                                                                    project_key="AD"))
        r = _at(ctx, root, "after_cycle_open")
        expect(r, 0, "03-jira-move (jira, command): PASS — 2 of 3 issue(s) in 'In Sdd Spec'",
               "⚠ 03-jira-move: AD-1 (Epic) not moved", problems=problems, label="after_cycle_open")
        data, _ = _result(root, "03-jira-move")
        warns = data.get("warnings") or []
        if len(warns) != 1 or "AD-1" not in warns[0] or "no transition to 'In Sdd Spec'" not in warns[0]:
            problems.append(f"after_cycle_open: a warnings {warns}")
        if sorted(jira.posts()) != ["/rest/api/2/issue/AD-2/transitions"]:
            problems.append(f"after_cycle_open: a POST-ok {jira.posts()} (a célstátuszban álló AD-3 nem kaphat)")
        for point, status in (("before_implement", "In Sdd Impl"), ("before_validate", "In Sdd Validate"),
                              ("after_create_pr", "In Human Review")):
            r = _at(ctx, root, point)
            expect(r, 0, f"PASS — 2 of 3 issue(s) in '{status}'", problems=problems, label=point)
            if [jira.issues[k]["status"] for k in ("AD-2", "AD-3")] != [status, status]:
                problems.append(f"{point}: a státuszok {[jira.issues[k]['status'] for k in ('AD-2', 'AD-3')]}")
        n = len(jira.posts())
        jira.issues["AD-2"]["status"] = jira.issues["AD-3"]["status"] = "In Sdd Validate"
        root = _proj(ctx, "tmap-stopped")
        _sources(root, [("AD-2", "main"), ("AD-3", "child")])
        _instance(root, "03-jira-move", "jira", run=[("after_create_pr", 10)],
                  settings=_settings(jira.url, "transition", transition_map=TMAP, project_key="AD"))
        r = _at(ctx, root, "after_create_pr", "--stopped")
        expect(r, 0, "SKIPPED — stopped run - no transition", problems=problems, label="--stopped")
        if len(jira.posts()) != n:
            problems.append("--stopped: POST történt")
        # egy sor (az epic): a léptetés is bejárja a gyerekeit, mint az olvasás — akkor is, ha a fázis
        # nem írta be őket a cycle-sources.md-be
        root1 = _proj(ctx, "tmap-one-row")
        _sources(root1, [("AD-1", "main")])
        _instance(root1, "03-jira-move", "jira", run=[("before_implement", 10)],
                  settings=_settings(jira.url, "transition", transition_map=TMAP, project_key="AD"))
        r = _at(ctx, root1, "before_implement")
        expect(r, 0, "PASS — 2 of 3 issue(s) in 'In Sdd Impl'", problems=problems, label="egy sor: bejárás")
        if [jira.issues[k]["status"] for k in ("AD-2", "AD-3")] != ["In Sdd Impl", "In Sdd Impl"]:
            problems.append(f"egy sor: a gyerekek státusza {[jira.issues[k]['status'] for k in ('AD-2', 'AD-3')]}")
        root2 = _proj(ctx, "tmap-none")
        _sources(root2, [("AD-1", "main"), ("AD-4", "given")])
        _instance(root2, "03-jira-move", "jira", run=[("before_implement", 10)],
                  settings=_settings(jira.url, "transition", transition_map=TMAP, project_key="AD",
                                     skip_issue_types=["Bug"]))
        r = _at(ctx, root2, "before_implement")
        expect(r, 0, "SKIPPED — no issue moved to 'In Sdd Impl'", "AD-1", problems=problems, label="egy sem lépett")
    finally:
        jira.close()
    return done(ctx, problems)


def _transition_ci(ctx):
    """E8b — CI-jelzővel a `before_validate` → `SKIPPED`, nincs POST; az `after_create_pr` vált;
    hiányzó `cycle-sources.md` → `SKIPPED`, kérés nélkül; `issues_from: branch` a mai módon."""
    problems = []
    jira = FakeJira()
    try:
        root = _proj(ctx, "tci")
        _sources(root, [("AD-2", "main")])
        _instance(root, "03-jira-move", "jira", run=[("before_validate", 10), ("after_create_pr", 10)],
                  settings=_settings(jira.url, "transition", transition_map=TMAP, project_key="AD"))
        r = _at(ctx, root, "before_validate", env={"CI": "true"})
        expect(r, 0, "SKIPPED — CI run - no transition on before_validate", problems=problems, label="CI before_validate")
        if jira.srv.requests:
            problems.append("CI before_validate: a plugin hívta a Jirát")
        r = _at(ctx, root, "after_create_pr", env={"CI": "true"})
        expect(r, 0, "PASS — 1 of 1 issue(s) in 'In Human Review'", problems=problems, label="CI after_create_pr")
        root2 = _proj(ctx, "tci-missing")
        _instance(root2, "03-jira-move", "jira", run=[("before_implement", 10)],
                  settings=_settings(jira.url, "transition", transition_map=TMAP, project_key="AD"))
        n = len(jira.srv.requests)
        r = _at(ctx, root2, "before_implement")
        expect(r, 0, "SKIPPED — no specs/cycle-01-x/cycle-sources.md", problems=problems, label="nincs cycle-sources")
        if len(jira.srv.requests) != n:
            problems.append("nincs cycle-sources: a plugin hívta a Jirát")
    finally:
        jira.close()
    return done(ctx, problems)


# ── check ───────────────────────────────────────────────────────────────────────

def _check_statuses(ctx):
    """E8b, `L35-D12` — a `check`: CI-jelzővel titokkal `PASS` Jira-hívás nélkül, titok nélkül
    `FAIL_FATAL`; a CI-n kívül a projekt státuszai: mind megvan → `PASS`; hiányzó státusz →
    `FAIL_FATAL` a jegytípussal és az elérhetőkkel; `skip_issue_types` mellett a kihagyott típus
    nem hiba; 401 → `FAIL_FATAL` a token teendőjével; 404 a `/myself` szerint a projekt hiánya vagy
    a rossz belépés."""
    problems = []
    jira = FakeJira()
    try:
        root = _project(ctx, "chk-ci")
        _instance(root, "03-jira-move", "jira", run=[("after_create_pr", 10)],
                  settings=_settings(jira.url, "transition", transition_map=TMAP, project_key="AD"))
        r = _run(ctx, root, "--check", "03-jira-move", env={"CI": "true"})
        expect(r, 2, "FAIL_FATAL", "JIRA_02_USER", problems=problems, label="CI titok nélkül")
        _secrets(root, JIRA_02_USER=EMAIL, JIRA_02_TOKEN=TOKEN)
        r = _run(ctx, root, "--check", "03-jira-move", env={"CI": "true"})
        expect(r, 0, "03-jira-move: PASS", problems=problems, label="CI titokkal")
        if jira.srv.requests:
            problems.append("CI check: a plugin hívta a Jirát")
        r = _run(ctx, root, "--check", "03-jira-move")
        expect(r, 2, "FAIL_FATAL", "issue type Epic: missing In Sdd Spec", "available: To Do, Done",
               problems=problems, label="hiányzó státusz")
        if jira.shape() != [("GET", "/rest/api/2/project/AD/statuses")]:
            problems.append(f"check: a kérések {jira.shape()}")
        _instance(root, "03-jira-move", "jira", run=[("after_create_pr", 10)],
                  settings=_settings(jira.url, "transition", transition_map=TMAP, project_key="AD",
                                     skip_issue_types=["Epic"]))
        r = _run(ctx, root, "--check", "03-jira-move")
        expect(r, 0, "PASS", "skipped issue types: Epic", problems=problems, label="skip_issue_types")
    finally:
        jira.close()
    bad = FakeJira(statuses_code=401)
    try:
        root = _proj(ctx, "chk-401")
        _instance(root, "03-jira-move", "jira", run=[("after_create_pr", 10)],
                  settings=_settings(bad.url, "transition", transition_map=TMAP, project_key="AD"))
        r = _run(ctx, root, "--check", "03-jira-move")
        expect(r, 2, "FAIL_FATAL", "HTTP 401", "JIRA_02_TOKEN", problems=problems, label="401")
        if TOKEN in (r.stdout or "") + (r.stderr or ""):
            problems.append("401: a token kiszivárgott")
    finally:
        bad.close()
    # Atlassian egy hibás belépést névtelen hívóként kezel: a 404 mögött a /myself dönti el, melyik baj.
    for signed_in, needle, label in ((True, "Jira project AD not found", "404 belépve"),
                                     (False, "does not accept the e-mail and token", "404 rossz belépéssel")):
        bad = FakeJira(statuses_code=404, signed_in=signed_in)
        try:
            root = _proj(ctx, f"chk-404-{signed_in}")
            _instance(root, "03-jira-move", "jira", run=[("after_create_pr", 10)],
                      settings=_settings(bad.url, "transition", transition_map=TMAP, project_key="AD"))
            r = _run(ctx, root, "--check", "03-jira-move")
            expect(r, 2, "FAIL_FATAL", needle, problems=problems, label=label)
            if not signed_in and "JIRA_02_USER" not in (r.stdout or ""):
                problems.append(f"{label}: a teendő nem nevezi a JIRA_02_USER-t")
        finally:
            bad.close()
    return done(ctx, problems)


def _check_connection(ctx):
    """improve-list36 — a nem `transition_map`-es példány `check`-je a CI-n kívül kipróbálja a
    kapcsolatot: `/myself` (belépve → `PASS` a fiók nevével, a projekttel; rossz belépés →
    `FAIL_FATAL` a token teendőjével), utána a `project_key` projektje (hiányzik → `FAIL_FATAL`);
    a CI-n nem hív."""
    problems = []
    for signed_in, key, code, needles, label in (
            (True, "AD", 0, ("PASS", "connected as", "project AD reachable"), "belépve"),
            (False, "AD", 2, ("FAIL_FATAL", "not accepted", "JIRA_02_USER"), "rossz belépés"),
            (True, "ZZ", 2, ("FAIL_FATAL", "Jira project ZZ not found"), "hiányzó projekt")):
        jira = FakeJira(signed_in=signed_in)
        try:
            root = _proj(ctx, f"conn-{label.replace(' ', '-')}")
            _instance(root, "02-jira-read", "jira", run=[("after_cycle_open", 10)],
                      settings=_settings(jira.url, "read", project_key=key))
            r = _run(ctx, root, "--check", "02-jira-read")
            expect(r, code, *needles, problems=problems, label=label)
            if TOKEN in (r.stdout or "") + (r.stderr or ""):
                problems.append(f"{label}: a token kiszivárgott")
            if signed_in and key == "AD":
                calls = len(jira.srv.requests)
                r = _run(ctx, root, "--check", "02-jira-read", env={"CI": "true"})
                expect(r, 0, "PASS", problems=problems, label="CI")
                if len(jira.srv.requests) != calls:
                    problems.append("CI check: a plugin hívta a Jirát")
        finally:
            jira.close()
    return done(ctx, problems)


def _setup_text(ctx):
    """E8b — a `jira` `setup.json`-ja a négy státusz kérdését (az ideális alapértékkel, a szövegben a
    tartalékkal), a projektkulcsot, a kihagyott típusokat és a jegyek forrását kérdezi; a `check` szövege a
    hibás sor újrakérdezését adja; a `00` prompt (hu, en) a négy státuszt említi."""
    import json
    from .t0scripts import ROOT
    problems = []
    jdir = ROOT / "prompts/plugins/jira"
    schema = json.loads((jdir / "setup.json").read_text(encoding="utf-8"))
    qs = {q["id"]: q for q in schema["questions"]}
    for point, ideal in (("after_cycle_open", "In Sdd Spec"), ("before_implement", "In Sdd Impl"),
                         ("before_validate", "In Sdd Validate"), ("after_create_pr", "In Human Review")):
        q = qs.get(f"transition_map.{point}")
        if not q or q.get("default") != ideal or q.get("empty") != "omit":
            problems.append(f"jira/setup.json: a `transition_map.{point}` kérdés hiányzik vagy nem {ideal!r}")
    for key in ("project_key", "skip_issue_types", "issues_from"):
        if key not in qs:
            problems.append(f"jira/setup.json: hiányzik a `{key}` kérdés")
    for lang, again in (("hu", "csak azt a sort"), ("en", "for that row only")):
        text = (jdir / "lang" / lang / "setup.json").read_text(encoding="utf-8")
        for needle in ("In Progress", "In Review", again):
            if needle not in text:
                problems.append(f"jira/lang/{lang}/setup.json: hiányzik {needle!r}")
    # a jira beállítását a `./alespec plugin setup jira` a `setup.json`-ból kérdezi; a `00` skill nem szól róla
    return done(ctx, problems)


CASES = [
    ("jira/read-cycle-sources", _read_cycle_sources),
    ("jira/transition-map", _transition_map),
    ("jira/transition-ci", _transition_ci),
    ("jira/check-statuses", _check_statuses),
    ("jira/check-connection", _check_connection),
    ("jira/setup-text", _setup_text),
]
