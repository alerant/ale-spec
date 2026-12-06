"""T0/scripts — a `confluence` gyári plugin (improve-list35 `L35-D8`, `L35-D9`, E9), token nélkül, egy
állapotot tartó hamis Confluence Cloud REST v2 ellen (`/wiki/api/v2`: folders, pages, properties).

A próba-projekt `docs-generated/` mappája: `README.md` (belső link az `architecture.md`-re és egy
`TI-*.md` tételre), `architecture.md` (tábla, lista, `mermaid` és `python` kódblokk), a
`test-inventory/unit/unit-inventory.md` összesítő és egy `TI-0001.md` tétel (ez nem kerül fel).
"""

import json
import urllib.parse

from .t0scripts import done, expect
from .t0plugins import _instance
from .t0plugins_notify import CYCLE, EMAIL, TOKEN, FakeServer, _project, _run, _secrets, closed_port

FOLDER = "4325642"
SPACE_ID = "77"


class FakeConfluence:
    def __init__(self, fail_post_title=None, fail_all=None, target_code=200, signed_in=True):
        self.pages, self.props, self.next_id = {}, {}, 1000
        self.signed_in = signed_in
        self.fail_post_title, self.fail_all, self.target_code = fail_post_title, fail_all, target_code
        self.srv = FakeServer(self.reply)
        self.url = self.srv.url

    def target(self, kind="folder", tid=FOLDER):
        return f"{self.url}/wiki/spaces/DT/{kind}/{tid}"

    def reply(self, m, p, h, b):
        path, _, query = p.partition("?")
        q = {k: v[0] for k, v in urllib.parse.parse_qs(query).items()}
        body = json.loads(b) if b else {}
        if self.fail_all and m == self.fail_all:
            return 500, {"message": "boom"}
        if path == "/wiki/rest/api/user/current" and m == "GET":
            return (200, {"type": "known", "accountId": "a1"}) if self.signed_in else (403, {"message": "anonymous"})
        if path == f"/wiki/api/v2/folders/{FOLDER}" and m == "GET":
            return (self.target_code, {"id": FOLDER, "spaceId": SPACE_ID}) if self.target_code == 200 \
                else (self.target_code, {"message": "no"})
        if path == "/wiki/api/v2/pages" and m == "GET":
            res = [dict(id=i, title=pg["title"], parentId=pg["parentId"], version={"number": pg["version"]})
                   for i, pg in self.pages.items() if pg["title"] == q.get("title") and pg["spaceId"] == q.get("space-id")]
            return 200, {"results": res}
        if path == "/wiki/api/v2/pages" and m == "POST":
            if self.fail_post_title and self.fail_post_title in body.get("title", ""):
                return 500, {"message": "cannot create"}
            pid = str(self.next_id)
            self.next_id += 1
            self.pages[pid] = {"title": body["title"], "spaceId": body["spaceId"], "parentId": body.get("parentId"),
                               "version": 1, "body": body["body"]["value"], "repr": body["body"]["representation"]}
            return 200, {"id": pid}
        parts = path.split("/")
        if len(parts) >= 6 and parts[4] == "pages" and parts[5] in self.pages:
            pid, pg = parts[5], self.pages[parts[5]]
            if len(parts) == 6 and m == "PUT":
                if body.get("version", {}).get("number") != pg["version"] + 1:
                    return 409, {"message": "version conflict"}
                pg.update(version=pg["version"] + 1, body=body["body"]["value"], title=body["title"],
                          parentId=body.get("parentId", pg["parentId"]))
                return 200, {"id": pid}
            if len(parts) == 6 and m == "GET":
                return 200, {"id": pid, "version": {"number": pg["version"]}}
            if len(parts) == 7 and parts[6] == "properties":
                props = self.props.setdefault(pid, {})
                if m == "GET":
                    pr = props.get(q.get("key"))
                    return 200, {"results": [pr] if pr else []}
                if m == "POST":
                    props[body["key"]] = {"id": f"p{pid}", "key": body["key"], "value": body["value"], "version": {"number": 1}}
                    return 200, props[body["key"]]
            if len(parts) == 8 and parts[6] == "properties" and m == "PUT":
                pr = self.props[pid][body["key"]]
                pr.update(value=body["value"], version={"number": pr["version"]["number"] + 1})
                return 200, pr
        return 404, {"message": f"unknown {m} {p}"}

    def writes(self):
        return [(r["method"], r["path"].split("?")[0]) for r in self.srv.requests if r["method"] in ("POST", "PUT")]

    def close(self):
        self.srv.close()


DOCS = {
    "README.md": "# Demo\n\nSee [the architecture](architecture.md) and [an item](test-inventory/unit/TI-0001.md).\n",
    "architecture.md": ("# Architecture\n\n- api\n  - routes\n- db\n\n| part | role |\n|---|---|\n| api | **REST** |\n\n"
                        "```mermaid\ngraph TD; A-->B\n```\n\n```python\nprint(1)\n```\n"),
    "test-inventory/unit/unit-inventory.md": "# Unit inventory\n\n| id | title |\n|---|---|\n| TI-0001 | login |\n",
    "test-inventory/unit/TI-0001.md": "# TI-0001\n",
}


def _proj(ctx, name, target, secrets=True, docs=True):
    root = _project(ctx, name)
    (root / "conventions.md").write_text(
        "# Projekt konvenciók\n\n- **Fő branch:** `main`\n\n## Projekt referenciák\n\n"
        f"- **Generált dokumentumok a Confluence-ben:** {target} — a generált dokumentumok helye\n", encoding="utf-8")
    if docs:
        for rel, text in DOCS.items():
            p = root / "docs-generated" / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text, encoding="utf-8")
    if secrets:
        _secrets(root, CONFLUENCE_06_USER=EMAIL, CONFLUENCE_06_TOKEN=TOKEN)
    _instance(root, "06-confluence", "confluence", run=[("after_doc_sync", 50)],
              settings={"user_env": "CONFLUENCE_06_USER", "token_env": "CONFLUENCE_06_TOKEN", "title_prefix": "demo"})
    return root


def _publish(ctx, root, *extra, env=None):
    return _run(ctx, root, "--point", "after_doc_sync", "--cycle-dir", CYCLE, "--no-model", *extra, env=env)


def _result(root):
    found = sorted(root.rglob("06-confluence/result.json"), key=lambda p: p.stat().st_mtime)
    return json.loads(found[-1].read_text(encoding="utf-8")) if found else {}


def _publish_cases(ctx):
    """E9 — létrehozás a mappa alá (`parentId`, `storage`), a három dokumentum (a `TI-*.md` nem);
    az átalakítás (címsor, beágyazott lista, tábla, `mermaid` és `python` kódmakró, belső link
    oldal-linkként, a fel nem tett fájlra mutató link sima szöveg az útvonallal); változatlan
    tartalom → nincs írás; megváltozott dokumentum → helyben frissítés új verzióval."""
    problems = []
    conf = FakeConfluence()
    try:
        root = _proj(ctx, "pub1", conf.target())
        r = _publish(ctx, root)
        expect(r, 0, "06-confluence (confluence, command): PASS — published 3 of 3 document(s): 3 created",
               problems=problems, label="létrehozás")
        titles = sorted(pg["title"] for pg in conf.pages.values())
        want = ["demo — README", "demo — architecture", "demo — test-inventory/unit/unit-inventory"]
        if titles != want:
            problems.append(f"létrehozás: a címek {titles} (várt {want})")
        for pg in conf.pages.values():
            if pg["parentId"] != FOLDER or pg["spaceId"] != SPACE_ID or pg["repr"] != "storage":
                problems.append(f"létrehozás: rossz cél / forma {pg['title']}: {pg['parentId']}, {pg['spaceId']}, {pg['repr']}")
        by_title = {pg["title"]: pg["body"] for pg in conf.pages.values()}
        readme, arch = by_title.get("demo — README", ""), by_title.get("demo — architecture", "")
        for needle, text, label in (
                ('<ri:page ri:content-title="demo — architecture" />', readme, "belső link"),
                ("an item (docs-generated/test-inventory/unit/TI-0001.md)", readme, "fel nem tett fájl linkje"),
                ("<h1>Architecture</h1>", arch, "címsor"),
                ("<ul><li>api<ul><li>routes</li></ul></li><li>db</li></ul>", arch, "beágyazott lista"),
                ("<td><strong>REST</strong></td>", arch, "tábla"),
                ('<ac:parameter ac:name="title">mermaid</ac:parameter>', arch, "mermaid"),
                ('<ac:parameter ac:name="language">python</ac:parameter>', arch, "kódblokk")):
            if needle not in text:
                problems.append(f"átalakítás ({label}): hiányzik {needle!r}")
        if "TI-0001" in " ".join(titles):
            problems.append("a TI-* tétel is felkerült")
        n = len(conf.writes())
        root2 = _proj(ctx, "pub2", conf.target())
        r = _publish(ctx, root2)
        expect(r, 0, "PASS — published 3 of 3 document(s): 0 created, 0 updated, 3 unchanged", problems=problems,
               label="változatlan")
        if len(conf.writes()) != n:
            problems.append(f"változatlan: írás történt {conf.writes()[n:]}")
        root3 = _proj(ctx, "pub3", conf.target())
        (root3 / "docs-generated/architecture.md").write_text("# Architecture\n\nchanged\n", encoding="utf-8")
        r = _publish(ctx, root3)
        expect(r, 0, "PASS — published 3 of 3 document(s): 0 created, 1 updated, 2 unchanged", problems=problems,
               label="frissítés")
        arch_pg = next(pg for pg in conf.pages.values() if pg["title"] == "demo — architecture")
        if arch_pg["version"] != 2 or "changed" not in arch_pg["body"]:
            problems.append(f"frissítés: verzió {arch_pg['version']}, törzs {arch_pg['body'][:60]!r}")
        if [w for w in conf.writes()[n:] if w[0] == "POST" and w[1] == "/wiki/api/v2/pages"]:
            problems.append("frissítés: új oldal jött létre a meglévő helyett")
        # a cél változott: a másutt álló (változatlan tartalmú) oldal a cél alá költözik
        readme_pg = next(pg for pg in conf.pages.values() if pg["title"] == "demo — README")
        readme_pg["parentId"] = "old-folder"
        root4 = _proj(ctx, "pub4", conf.target())
        (root4 / "docs-generated/architecture.md").write_text("# Architecture\n\nchanged\n", encoding="utf-8")
        r = _publish(ctx, root4)
        expect(r, 0, "PASS — published 3 of 3 document(s): 0 created, 1 updated, 2 unchanged",
               "moved under the target: docs-generated/README.md", problems=problems, label="költöztetés")
        if readme_pg["parentId"] != FOLDER:
            problems.append(f"költöztetés: a README szülője {readme_pg['parentId']}")
    finally:
        conf.close()
    return done(ctx, problems)


def _error_cases(ctx):
    """E9 — egy oldal hibája → `PASS` és `warnings` sor (a futtató `⚠ 06-confluence: …`); minden
    írás hibás → `SKIPPED` + `warnings`; elérhetetlen szerver → `SKIPPED` + `warnings` a pótló
    paranccsal; hiányzó token futáskor → `SKIPPED` + `warnings`; megállás-ág → `SKIPPED`."""
    problems = []
    conf = FakeConfluence(fail_post_title="architecture")
    try:
        root = _proj(ctx, "err1", conf.target())
        r = _publish(ctx, root)
        expect(r, 0, "PASS — published 2 of 3 document(s)", "⚠ 06-confluence: docs-generated/architecture.md not published",
               "--only 06-confluence", problems=problems, label="egy oldal hibás")
    finally:
        conf.close()
    conf = FakeConfluence(fail_all="POST")
    try:
        root = _proj(ctx, "err2", conf.target())
        r = _publish(ctx, root)
        expect(r, 0, "SKIPPED — nothing published: 3 page(s) failed", "⚠ 06-confluence:", problems=problems,
               label="minden hibás")
        # a plugin „publish again” parancsa: a lefutott, nem javítható ponton a nem `PASS` példány
        # `--only`-val újra fut, a hiba megszűnte után közzétesz
        conf.fail_all = None
        r = _publish(ctx, root, "--only", "06-confluence")
        expect(r, 0, "PASS — published 3 of 3 document(s): 3 created", problems=problems, label="publish again (--only)")
        r = _publish(ctx, root, "--only", "06-confluence")
        if r.returncode == 0:
            problems.append("--only egy már PASS példányra a nem javítható ponton: nem utasította el")
        if len(conf.pages) != 3:
            problems.append(f"publish again: {len(conf.pages)} oldal jött létre, nem 3")
    finally:
        conf.close()
    root = _proj(ctx, "err3", f"http://127.0.0.1:{closed_port()}/wiki/spaces/DT/folder/{FOLDER}")
    r = _publish(ctx, root)
    expect(r, 0, "SKIPPED — nothing published: Confluence unreachable", "⚠ 06-confluence:", "--only 06-confluence",
           problems=problems, label="elérhetetlen")
    data = _result(root)
    if not data.get("warnings"):
        problems.append("elérhetetlen: nincs warnings a válaszban")
    conf = FakeConfluence()
    try:
        root = _proj(ctx, "err4", conf.target(), secrets=False)
        r = _publish(ctx, root)
        expect(r, 0, "SKIPPED — secret CONFLUENCE_06_USER, CONFLUENCE_06_TOKEN is not set", "⚠ 06-confluence:",
               problems=problems, label="nincs token")
        root = _proj(ctx, "err5", conf.target())
        r = _publish(ctx, root, "--stopped")
        expect(r, 0, "SKIPPED — stopped run - nothing published", problems=problems, label="--stopped")
        if conf.srv.requests:
            problems.append("nincs token / --stopped: a plugin hívta a Confluence-t")
    finally:
        conf.close()
    return done(ctx, problems)


def _check_cases(ctx):
    """E9, `L35-D8` — a `check`: hiányzó cél-sor → `FAIL_FATAL` a `/as-project-setup references`
    teendővel; nem mappa / oldal URL → `FAIL_FATAL`; hiányzó titok → `FAIL_FATAL`; a CI-ben titokkal
    `PASS` hívás nélkül; a CI-n kívül: olvasható cél → `PASS`, 401 → `FAIL_FATAL` a token teendőjével,
    404 → `FAIL_FATAL` (rossz belépésnél a belépés teendőjével); a futás hiányzó cél-sorral → `FAIL_FATAL`."""
    problems = []
    conf = FakeConfluence()
    try:
        root = _proj(ctx, "chk1", "nincs — még nincs döntés")
        r = _run(ctx, root, "--check", "06-confluence")
        expect(r, 2, "FAIL_FATAL", "no Confluence target", "/as-project-setup references", problems=problems,
               label="nincs cél")
        r = _publish(ctx, root)
        expect(r, 2, "FAIL_FATAL", "no Confluence target", problems=problems, label="futás cél nélkül")
        root = _proj(ctx, "chk2", f"{conf.url}/wiki/spaces/DT/overview")
        r = _run(ctx, root, "--check", "06-confluence")
        expect(r, 2, "FAIL_FATAL", "is not a folder or page URL", problems=problems, label="rossz URL")
        root = _proj(ctx, "chk3", conf.target(), secrets=False)
        r = _run(ctx, root, "--check", "06-confluence")
        expect(r, 2, "FAIL_FATAL", "CONFLUENCE_06_USER", problems=problems, label="nincs titok")
        _secrets(root, CONFLUENCE_06_USER=EMAIL, CONFLUENCE_06_TOKEN=TOKEN)
        r = _run(ctx, root, "--check", "06-confluence", env={"CI": "true"})
        expect(r, 0, "06-confluence: PASS", "CI: Confluence not called", problems=problems, label="CI")
        if conf.srv.requests:
            problems.append("CI check: a plugin hívta a Confluence-t")
        r = _run(ctx, root, "--check", "06-confluence")
        expect(r, 0, "06-confluence: PASS", f"folder {FOLDER}", problems=problems, label="olvasható cél")
    finally:
        conf.close()
    for code, signed_in, needle, label in ((401, True, "HTTP 401", "401"), (404, True, "is not found", "404"),
                                           (404, False, "does not accept the e-mail and token", "404 rossz belépéssel")):
        bad = FakeConfluence(target_code=code, signed_in=signed_in)
        try:
            root = _proj(ctx, f"chk-{code}-{signed_in}", bad.target())
            r = _run(ctx, root, "--check", "06-confluence")
            expect(r, 2, "FAIL_FATAL", needle, problems=problems, label=label)
            if TOKEN in (r.stdout or "") + (r.stderr or ""):
                problems.append(f"{label}: a token kiszivárgott")
        finally:
            bad.close()
    return done(ctx, problems)


CASES = [
    ("confluence/publish", _publish_cases),
    ("confluence/errors", _error_cases),
    ("confluence/check", _check_cases),
]
