#!/usr/bin/env python3
"""confluence — publishes the project's generated documents to Confluence (ale-spec plugin, contract 1).

What: the top-level files of `docs-generated/` (`*.md`, one page each) and, per test category, the
summary `docs-generated/test-inventory/<category>/<category>-inventory.md` (one page each; the
single `TI-*.md` items are not published). Where: the target of the project's `conventions.md` line
`**Generált dokumentumok a Confluence-ben:**` / `**Generated docs in Confluence:**` — a Confluence
folder (`.../wiki/spaces/<KEY>/folder/<id>`) or a parent page (`.../wiki/spaces/<KEY>/pages/<id>`).
Default anchor: `after_doc_sync` (after the green gate of 08, before its closing commit).

How (Confluence Cloud REST v2, `/wiki/api/v2`): the space id from the target (`GET /folders/<id>` or
`GET /pages/<id>`); per document a stable title, `<title_prefix> — <path without .md>` (the prefix
defaults to the project folder's name); the existing page is found by title in the space
(`GET /pages?space-id=..&title=..`) and updated in place with a new version (`PUT /pages/<id>`; a page
found under another parent, e.g. an earlier target, is moved under the target with `parentId`), else
created under the target (`POST /pages`, `parentId`). A content fingerprint (SHA-256 of the storage
body) is kept in the page property `alespec-fingerprint`; unchanged content -> no new version.
The markdown -> storage conversion is this file's own code (standard library only): headings,
paragraphs, lists (nested by indentation), tables, fenced code (a code macro; `mermaid` too, titled
so), block quotes, rules, inline code, bold, italic, links. A link to another published document
becomes a Confluence page link; a link to a repository file that is not published (e.g. a `TI-*.md`
item) stays plain text with the file's repository path; an external link stays a link.

plugin_settings
    base_url       e.g. https://example.atlassian.net — empty: taken from the target URL
    deployment     cloud (Confluence Data Center has no REST v2: not supported)
    user_env       the NAME of the variable that holds the account e-mail
    token_env      the NAME of the secret that holds the Atlassian API token
    title_prefix   the page titles' prefix (empty: the project folder's name)
    skip_in_ci     true = never runs on a CI runner (CI=true / AS_CI_RUN=1)
    only_in_ci     true = runs only on a CI runner
    http_timeout   seconds per HTTP call (default 30)

Errors at run time (the server unreachable, an HTTP error, a missing secret) -> `SKIPPED` with the
reason and a `warnings` line (the doc-sync commit never waits for Confluence; publish again with
`plugin-run.py --point after_doc_sync --cycle-dir <cycle> --only <instance>`); a single page that
fails is a `warnings` line, the others go on (at least one published -> `PASS`). A stopped run
(`point.stopped`) publishes nothing (`SKIPPED`). Missing or invalid settings, or no target line in
`conventions.md` -> `FAIL_FATAL` (`/as-project-setup <instance>` or `/as-project-setup references`).

action: check — the settings, the target line and the secrets; off a CI runner it also reads the
target (`GET /folders/<id>` or `/pages/<id>`): HTTP 401/403 -> FAIL_FATAL with the token's next
step; 404 -> FAIL_FATAL: the login is wrong when /wiki/rest/api/user/current refuses it (Atlassian
answers a wrong login anonymously), otherwise the target is not found. On a CI runner it never calls Confluence.
"""

import base64
import hashlib
import html
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import alespec_plugin as ap

DOCS = "docs-generated"
FINGERPRINT_KEY = "alespec-fingerprint"
TARGET_RE = re.compile(r"^(https?://[^/]+)(?:/wiki)?/spaces/([^/]+)/(folder|pages)/(\d+)")


class Skip(Exception):
    pass


class HTTPFail(Exception):
    def __init__(self, code, text):
        super().__init__(text)
        self.code = code


# ── settings ───────────────────────────────────────────────────────────────────

def setup_hint(ctx):
    return f"Run /as-project-setup {ctx.instance} to fix the settings in .alespec-plugins/{ctx.instance}/config.json."


def parse_target(url):
    m = TARGET_RE.match(str(url or "").strip())
    if not m:
        return None
    return {"origin": m.group(1), "space_key": m.group(2), "kind": m.group(3), "id": m.group(4)}


def settings_problem(s):
    dep = str(s.get("deployment") or "cloud").strip().lower()
    if dep != "cloud":
        return f"deployment must be cloud (Confluence Data Center has no REST v2), got {dep!r}"
    base = str(s.get("base_url") or "").strip()
    if base and not re.match(r"^https?://\S+$", base):
        return "base_url is not an http(s) URL"
    if not str(s.get("token_env") or "").strip():
        return "token_env is empty - the name of the token secret is missing"
    if not str(s.get("user_env") or "").strip():
        return "user_env is empty - Confluence Cloud needs the name of the variable holding the account e-mail"
    if s.get("skip_in_ci") and s.get("only_in_ci"):
        return "skip_in_ci and only_in_ci are both true"
    return None


def target_or_fatal(ctx):
    url = ctx.reference("publish")
    hint = ("Run /as-project-setup references and fill the line 'Generált dokumentumok a Confluence-ben' / "
            "'Generated docs in Confluence' of conventions.md with the target folder or parent page URL.")
    if not url:
        ctx.finish(ap.FAIL_FATAL, "conventions.md has no Confluence target for the generated documents", instructions=hint)
    t = parse_target(url)
    if not t:
        ctx.finish(ap.FAIL_FATAL, f"the Confluence target {url} is not a folder or page URL (.../spaces/<KEY>/folder/<id>"
                                  " or .../spaces/<KEY>/pages/<id>)", instructions=hint)
    return t


def needed_secrets(s):
    return [str(s["user_env"]).strip(), str(s["token_env"]).strip()]


# ── HTTP ───────────────────────────────────────────────────────────────────────

class Confluence:
    def __init__(self, ctx, s, target):
        self.base = (str(s.get("base_url") or "").strip().rstrip("/") or target["origin"]) + "/wiki/api/v2"
        self.site = self.base[: -len("/api/v2")]
        self.timeout = float(s.get("http_timeout") or 30)
        user = ctx.secret(str(s["user_env"]).strip())
        token = ctx.secret(str(s["token_env"]).strip())
        self.auth = "Basic " + base64.b64encode(f"{user}:{token}".encode("utf-8")).decode("ascii")

    def signed_in(self):
        """Atlassian answers a wrong login as an anonymous caller: a 404 then hides a bad e-mail or token."""
        req = urllib.request.Request(self.site + "/rest/api/user/current",
                                     headers={"Authorization": self.auth, "Accept": "application/json",
                                              "User-Agent": "ale-spec-confluence"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8", "replace") or "{}")
        except (urllib.error.URLError, OSError, ValueError):
            return False
        return isinstance(data, dict) and data.get("type") != "anonymous"

    def call(self, method, path, body=None):
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method,
                                     headers={"Authorization": self.auth, "Accept": "application/json",
                                              "Content-Type": "application/json", "User-Agent": "ale-spec-confluence"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            hint = " (check the token and its permissions)" if e.code in (401, 403) else ""
            raise HTTPFail(e.code, f"Confluence answered HTTP {e.code} on {method} {path.split('?')[0]}{hint}")
        except (urllib.error.URLError, OSError, ValueError) as e:
            raise Skip(f"Confluence unreachable at {self.site} ({getattr(e, 'reason', e)})")
        try:
            return json.loads(raw) if raw.strip() else {}
        except ValueError:
            raise HTTPFail(0, f"Confluence answered non-JSON on {method} {path.split('?')[0]}")


# ── markdown -> storage ────────────────────────────────────────────────────────

def _cdata(text):
    return "<![CDATA[" + text.replace("]]>", "]]]]><![CDATA[>") + "]]>"


class Converter:
    """Markdown of one document -> Confluence storage format. `titles`: {repo path: page title} of the
    published documents; `here`: the document's repo path (for relative links)."""

    def __init__(self, titles, here):
        self.titles = titles
        self.here = here

    def link(self, text, href):
        label = self.inline(text, links=False)
        if re.match(r"^[a-z][a-z0-9+.-]*:", href, re.IGNORECASE):
            return f'<a href="{html.escape(href, quote=True)}">{label}</a>'
        path = href.split("#", 1)[0]
        if not path:
            return label
        target = (Path(self.here).parent / urllib.parse.unquote(path)).as_posix()
        parts = []
        for p in target.split("/"):
            if p == "..":
                if parts:
                    parts.pop()
            elif p not in ("", "."):
                parts.append(p)
        target = "/".join(parts)
        title = self.titles.get(target)
        if title:
            return (f'<ac:link><ri:page ri:content-title="{html.escape(title, quote=True)}" />'
                    f"<ac:plain-text-link-body>{_cdata(re.sub(r'[`*_]', '', text))}</ac:plain-text-link-body></ac:link>")
        return f"{label} ({html.escape(target)})"

    def inline(self, text, links=True):
        out, i = [], 0
        pattern = re.compile(r"`([^`]+)`|\[([^\]]+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|\*\*(.+?)\*\*|__(.+?)__"
                             r"|(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])|(?<![\w_])_(?!\s)(.+?)(?<!\s)_(?![\w_])")
        for m in pattern.finditer(text):
            out.append(html.escape(text[i:m.start()], quote=False))
            if m.group(1) is not None:
                out.append(f"<code>{html.escape(m.group(1), quote=False)}</code>")
            elif m.group(2) is not None:
                out.append(self.link(m.group(2), m.group(3)) if links else html.escape(m.group(2), quote=False))
            elif m.group(4) is not None or m.group(5) is not None:
                out.append(f"<strong>{self.inline(m.group(4) or m.group(5), links)}</strong>")
            else:
                out.append(f"<em>{self.inline(m.group(6) or m.group(7), links)}</em>")
            i = m.end()
        out.append(html.escape(text[i:], quote=False))
        return "".join(out)

    @staticmethod
    def _cells(line):
        body = line.strip()
        if body.startswith("|"):
            body = body[1:]
        if body.endswith("|") and not body.endswith("\\|"):
            body = body[:-1]
        return [c.replace("\\|", "|").strip() for c in re.split(r"(?<!\\)\|", body)]

    def convert(self, text):
        lines = text.replace("\r\n", "\n").split("\n")
        out, para, i = [], [], 0

        def flush():
            if para:
                out.append("<p>" + self.inline(" ".join(x.strip() for x in para)) + "</p>")
                para.clear()

        while i < len(lines):
            line = lines[i]
            fence = re.match(r"^\s*(```+|~~~+)\s*([\w+-]*)", line)
            if fence:
                flush()
                mark, lang = fence.group(1), fence.group(2).lower()
                body = []
                i += 1
                while i < len(lines) and not lines[i].strip().startswith(mark):
                    body.append(lines[i])
                    i += 1
                i += 1
                params = ""
                if lang == "mermaid":
                    params = '<ac:parameter ac:name="title">mermaid</ac:parameter>'
                elif lang:
                    params = f'<ac:parameter ac:name="language">{html.escape(lang)}</ac:parameter>'
                out.append(f'<ac:structured-macro ac:name="code">{params}'
                           f"<ac:plain-text-body>{_cdata(chr(10).join(body))}</ac:plain-text-body></ac:structured-macro>")
                continue
            h = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
            if h:
                flush()
                n = len(h.group(1))
                out.append(f"<h{n}>{self.inline(h.group(2))}</h{n}>")
                i += 1
                continue
            if re.match(r"^\s*([-*_])(\s*\1){2,}\s*$", line):
                flush()
                out.append("<hr />")
                i += 1
                continue
            if line.strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:|-]+\|?\s*$", lines[i + 1]) \
                    and "-" in lines[i + 1]:
                flush()
                head = self._cells(line)
                rows = []
                i += 2
                while i < len(lines) and lines[i].strip().startswith("|"):
                    rows.append(self._cells(lines[i]))
                    i += 1
                tab = ["<table><tbody>", "<tr>" + "".join(f"<th>{self.inline(c)}</th>" for c in head) + "</tr>"]
                for r in rows:
                    r = (r + [""] * len(head))[: max(len(head), len(r))]
                    tab.append("<tr>" + "".join(f"<td>{self.inline(c)}</td>" for c in r) + "</tr>")
                tab.append("</tbody></table>")
                out.append("".join(tab))
                continue
            if re.match(r"^\s*>", line):
                flush()
                quote = []
                while i < len(lines) and re.match(r"^\s*>", lines[i]):
                    quote.append(re.sub(r"^\s*>\s?", "", lines[i]))
                    i += 1
                out.append("<blockquote>" + self.convert("\n".join(quote)) + "</blockquote>")
                continue
            if re.match(r"^\s*(?:[-*+]|\d+[.)])\s+", line):
                flush()
                block = []
                while i < len(lines) and (re.match(r"^\s*(?:[-*+]|\d+[.)])\s+", lines[i])
                                          or (lines[i].startswith("  ") and lines[i].strip() and block)):
                    block.append(lines[i])
                    i += 1
                out.append(self.list_block(block))
                continue
            if not line.strip():
                flush()
                i += 1
                continue
            para.append(line)
            i += 1
        flush()
        return "".join(out)

    def list_block(self, block):
        """Nested lists by indentation (a deeper item belongs to the item above it)."""
        items = []
        for line in block:
            m = re.match(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$", line)
            if m:
                items.append([len(m.group(1).expandtabs(4)), "ol" if m.group(2)[0].isdigit() else "ul", m.group(3)])
            elif items:
                items[-1][2] += " " + line.strip()

        def build(i, indent):
            parts = [f"<{items[i][1]}>"]
            tag = items[i][1]
            while i < len(items) and items[i][0] >= indent and not (items[i][0] == indent and items[i][1] != tag):
                li = "<li>" + self.inline(items[i][2])
                i += 1
                if i < len(items) and items[i][0] > indent:
                    sub, i = build(i, items[i][0])
                    li += sub
                parts.append(li + "</li>")
            parts.append(f"</{tag}>")
            return "".join(parts), i

        out, i = [], 0
        while i < len(items):
            sub, i = build(i, items[i][0])
            out.append(sub)
        return "".join(out)


# ── publishing ─────────────────────────────────────────────────────────────────

def documents(root):
    base = Path(root) / DOCS
    if not base.is_dir():
        return []
    docs = sorted(p for p in base.glob("*.md") if p.is_file())
    inv = base / "test-inventory"
    if inv.is_dir():
        for cat in sorted(p for p in inv.iterdir() if p.is_dir()):
            f = cat / f"{cat.name}-inventory.md"
            if f.is_file():
                docs.append(f)
    return [p.relative_to(root).as_posix() for p in docs]


def title_of(prefix, rel):
    return f"{prefix} — {rel[len(DOCS) + 1:-3] if rel.endswith('.md') else rel[len(DOCS) + 1:]}"


def publish_one(api, space_id, target, rel, title, body):
    q = urllib.parse.urlencode({"space-id": space_id, "title": title, "status": "current", "body-format": "storage"})
    found = (api.call("GET", "/pages?" + q).get("results") or [])
    digest = hashlib.sha256(body.encode("utf-8")).hexdigest()
    if found:
        page = found[0]
        pid = str(page.get("id"))
        # a cím a térben egyedi: egy másutt (egy korábbi cél alatt) álló oldalt a frissítés a
        # mostani cél alá költöztet — a cél a `conventions.md` sora, ha az változik, az oldalak követik
        moved = str(page.get("parentId") or "") != str(target["id"])
        props = api.call("GET", f"/pages/{pid}/properties?" + urllib.parse.urlencode({"key": FINGERPRINT_KEY}))
        prop = (props.get("results") or [None])[0]
        if prop and str(prop.get("value")) == digest and not moved:
            return pid, "unchanged"
        number = int(((page.get("version") or {}).get("number")) or 0)
        if not number:
            number = int(((api.call("GET", f"/pages/{pid}").get("version") or {}).get("number")) or 1)
        update = {"id": pid, "status": "current", "title": title,
                  "body": {"representation": "storage", "value": body},
                  "version": {"number": number + 1, "message": "ale-spec doc-sync"}}
        if moved:
            update["parentId"] = target["id"]
        api.call("PUT", f"/pages/{pid}", update)
        if prop:
            api.call("PUT", f"/pages/{pid}/properties/{prop.get('id')}",
                     {"key": FINGERPRINT_KEY, "value": digest,
                      "version": {"number": int((prop.get("version") or {}).get("number") or 1) + 1}})
        else:
            api.call("POST", f"/pages/{pid}/properties", {"key": FINGERPRINT_KEY, "value": digest})
        return pid, "moved" if moved else "updated"
    created = api.call("POST", "/pages", {"spaceId": space_id, "status": "current", "title": title,
                                          "parentId": target["id"],
                                          "body": {"representation": "storage", "value": body}})
    pid = str(created.get("id"))
    api.call("POST", f"/pages/{pid}/properties", {"key": FINGERPRINT_KEY, "value": digest})
    return pid, "created"


def space_id_of(api, target):
    path = f"/folders/{target['id']}" if target["kind"] == "folder" else f"/pages/{target['id']}"
    data = api.call("GET", path)
    sid = data.get("spaceId")
    if not sid:
        raise HTTPFail(0, f"the Confluence target {target['kind']} {target['id']} has no spaceId")
    return str(sid)


def check(ctx, s):
    problem = settings_problem(s)
    if problem:
        ctx.finish(ap.FAIL_FATAL, problem, instructions=setup_hint(ctx))
    target = target_or_fatal(ctx)
    if s.get("skip_in_ci") and ap.in_ci():
        ctx.finish(ap.PASS, "skip_in_ci: true - this instance does not run on CI, the secrets are not needed here")
    missing = [n for n in needed_secrets(s) if not ctx.has_secret(n)]
    if missing:
        names = ", ".join(missing)
        if s.get("only_in_ci") and not ap.in_ci():
            ctx.finish(ap.PASS, f"settings complete; {names} not set locally (only_in_ci: must be in the CI secret store)")
        ctx.finish(ap.FAIL_FATAL, f"secret {names} is not set (confluence)",
                   instructions="Put " + " and ".join(f"{n}=..." for n in missing)
                                + " into .alespec-secrets/local.env (create the file if missing; on CI: the CI secret store).")
    if ap.in_ci():
        ctx.finish(ap.PASS, f"confluence configured ({', '.join(needed_secrets(s))} set; CI: Confluence not called)")
    api = Confluence(ctx, s, target)
    try:
        space_id_of(api, target)
    except HTTPFail as e:
        auth = ("Check " + " and ".join(needed_secrets(s)) + " in .alespec-secrets/local.env: the _USER line holds"
                " the account's e-mail, the _TOKEN line an API token of the same account (id.atlassian.com, Security,"
                " Create API token - not the scoped variant; the account needs write access to the space), then run"
                " the check again.")
        if e.code in (401, 403):
            ctx.finish(ap.FAIL_FATAL, f"Confluence answered HTTP {e.code} - the token or the e-mail is not accepted",
                       instructions=auth)
        if e.code == 404 and not api.signed_in():
            ctx.finish(ap.FAIL_FATAL, f"Confluence does not accept the e-mail and token, so the target {target['kind']}"
                       f" {target['id']} looks missing (HTTP 404 to an anonymous caller)", instructions=auth)
        if e.code == 404:
            ctx.finish(ap.FAIL_FATAL, f"the Confluence target {target['kind']} {target['id']} is not found (HTTP 404)",
                       instructions="Check the target URL in conventions.md (/as-project-setup references) and the"
                                    " account's access to the space.")
        ctx.finish(ap.FAIL_FATAL, str(e), instructions="Check base_url and the target URL, then run the check again.")
    except Skip as e:
        ctx.finish(ap.FAIL_FATAL, str(e), instructions="Check base_url and the network, then run the check again.")
    ctx.finish(ap.PASS, f"confluence configured; target {target['kind']} {target['id']} in space {target['space_key']} readable")


def main():
    ctx = ap.context()
    s = ctx.settings()
    if ctx.action == "check":
        check(ctx, s)
    if ctx.action == "teardown":
        ctx.finish(ap.SKIPPED, "confluence has nothing to tear down")
    problem = settings_problem(s)
    if problem:
        ctx.finish(ap.FAIL_FATAL, problem, instructions=setup_hint(ctx))
    target = target_or_fatal(ctx)
    if s.get("skip_in_ci") and ap.in_ci():
        ctx.finish(ap.SKIPPED, "skip_in_ci: true and this is a CI run - Confluence not called")
    if s.get("only_in_ci") and not ap.in_ci():
        ctx.finish(ap.SKIPPED, "only_in_ci: true and this is not a CI run - Confluence not called")
    if (ctx.point or {}).get("stopped"):
        ctx.finish(ap.SKIPPED, "stopped run - nothing published")
    again = f"publish again: plugin-run.py --point after_doc_sync --cycle-dir <cycle> --only {ctx.instance}"
    missing = [n for n in needed_secrets(s) if not ctx.has_secret(n)]
    if missing:
        why = f"secret {', '.join(missing)} is not set - Confluence not called"
        ctx.finish(ap.SKIPPED, why, warnings=[f"{why}; {again}"],
                   instructions="Put " + " and ".join(f"{n}=..." for n in missing) + " into .alespec-secrets/local.env.")
    root = Path(ctx.project_root)
    docs = documents(root)
    if not docs:
        ctx.finish(ap.SKIPPED, f"no {DOCS}/ documents to publish")
    prefix = str(s.get("title_prefix") or "").strip() or root.resolve().name
    titles = {rel: title_of(prefix, rel) for rel in docs}
    api = Confluence(ctx, s, target)
    try:
        space_id = space_id_of(api, target)
    except (HTTPFail, Skip) as e:
        why = f"nothing published: {e}"
        ctx.finish(ap.SKIPPED, why, warnings=[f"{why}; {again}"])
    rows, warnings, counts, moved = [], [], {"created": 0, "updated": 0, "unchanged": 0}, []
    for rel in docs:
        body = Converter(titles, rel).convert((root / rel).read_text(encoding="utf-8"))
        try:
            pid, result = publish_one(api, space_id, target, rel, titles[rel], body)
            if result == "moved":
                moved.append(rel)
                result = "updated (moved under the target)"
            counts[result.split()[0]] += 1
            rows.append((rel, titles[rel], result, f"{api.site}/spaces/{target['space_key']}/pages/{pid}"))
        except (HTTPFail, Skip) as e:
            rows.append((rel, titles[rel], f"failed: {e}", ""))
            warnings.append(f"{rel} not published: {e}")
    lines = [f"# Confluence publishing ({target['kind']} {target['id']}, space {target['space_key']})", "",
             "| document | page title | result | page |", "|---|---|---|---|"]
    lines += [f"| `{r}` | {t} | {res} | {url} |" for r, t, res, url in rows]
    (ctx.out_dir / "publish.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    done_n = sum(counts.values())
    summary = f"{counts['created']} created, {counts['updated']} updated, {counts['unchanged']} unchanged"
    if not done_n:
        ctx.finish(ap.SKIPPED, f"nothing published: {len(warnings)} page(s) failed", reports=["publish.md"],
                   warnings=warnings + [again])
    if warnings:
        warnings.append(again)
    if moved:
        warnings.append(f"{len(moved)} page(s) stood elsewhere in the space (an earlier target) and were "
                        f"moved under the target: {', '.join(moved)}")
    ctx.finish(ap.PASS, f"published {done_n} of {len(docs)} document(s): {summary}", reports=["publish.md"],
               warnings=warnings)


if __name__ == "__main__":
    main()
