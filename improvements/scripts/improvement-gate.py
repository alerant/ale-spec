#!/usr/bin/env python3
"""Gates of the framework's development rounds: sequence number, implementation and merge.

The developer skills (`improvements/improvement-prompts/skills/asdev-*`) call this so that the
order is decided by a measurement, not by their own judgement.

Subcommands:
  next-number                 the next main sequence number (the largest integer number + 1; besides
                              the lists in the working tree, the names and lists of the local and
                              remote branches count too)
  next-number --under N       the next free sub-number under `N` (`N.M`), the same way
  can-implement <list>        whether the implementation may start (or continue)
  can-merge <list>            whether the round may be merged
  doc-check <list>            whether every decision of section 3 has a row in section 9
  issues <list>               the round's source issues: the URLs of the header's `> **Forrás:**` /
                              `> **Source:**` line (one per line; no such line: empty output)
  release-issues <tag>        the source issues of the rounds merged in the `<tag>..main` range:
                              one `<URL>\t<list>` per line (no such round: empty output)

`<list>` may be a path (`improvements/improvement-cycles/improve-list21.1.md`), a file name
(`improve-list21.1.md`, `bugfix-2026-10-10-slug.md`) or a short name (`list21.1`, `21.1`).

The rounds of the spec-kit adoption (`list-speckit-0N`) live in a separate folder
(`improvements/improvement-cycles/spec-kit-analysis/improvement-cycles/improve-list-speckit-0N.md`),
and the folder's `prompt.md` drives them, not the `/asdev-*` skills. The gates are the same; the
short name is `list-speckit-0N` (or `speckit-0N`), the commit subjects `docs: list-speckit-0N — …`.
Here `can-merge` means that the round may be closed on the shared `speckit-adoption` branch.
`next-number` does not count these rounds.

`can-implement`:
  - the header is `Végrehajtásra kész` / `Ready for implementation`, and neither the list nor its
    `-tasks.md` changed since the validating commit (its subject: `docs: improve-listNN — validálva…`
    / `— validated…`, or `docs: bugfix-<slug> — validálva…` / `— validated…`); or
  - the header is `Végrehajtás alatt` / `In implementation` (an interrupted implementation), and
    since the validating commit only traces of the implementation changed in the two files: the
    status line, `[ ]` → `[x]` ticks and new lines of the Log section;
  - and there is no open question: no `[ ]` line with a `` `Q…` `` ID in section B of the
    `-tasks.md`, and no open-question word (`nyitva` / `open`) in the Questions section of the list;
  - and `doc-check` passes.
`can-merge`: the header is `Végrehajtás kész` / `Implementation done`, the Execution section of the
`-tasks.md` is fully ticked, `improvement-status.py --check` is green, the page of every affected
row of section 9 changed in the round's diff, and under `tests/results/` there is a green
**targeted** framework-test run (`tests/run-framework-test.py --auto`) for this list: the plan of
`summary.json` is this list; its `targeted` base is the round's starting commit (`git merge-base
HEAD main`), so it covers the round's whole diff; with a `type: e2e` plan the end-to-end run ran
too (the old `type: auto` reads as `targeted`); a full-matrix run (`--type auto`) does not close a
round; the run's commit is an ancestor of the branch tip (or the tip itself), since then only the
round's own files changed (the list, the `-tasks.md`, the `-validation.md`, the status table), and
at the time of the run the working tree was clean, or only these files were dirty. `tests/results/`
is git-ignored: the gate runs on the machine and in the clone where the implementation ran.

`issues`: looks for the `> **Forrás:** <URL>, <URL>…` (or `Source:`) line in the first
`HEADER_LINES` lines (comma-separated); every item must have the form
`https://github.com/<owner>/<repo>/issues/<n>`, otherwise `BLOCKED` (`exit 1`).
`asdev-merge-and-release` closes these issues at the merge.

`release-issues`: for the "Fixed issues" section of the release notes. Of the rounds, those whose
header is `Master merge kész` / `Merged to main` and whose merge commit (the first main-line commit
that contains the branch tip — with the merge detection of `improvement-status.py`, one source) is
not in `<tag>` but is in `main`; the URLs of their source line, by the rule of `issues` (a bad
item → `BLOCKED`, `exit 1`). Unknown tag → `exit 2`.

**Two languages.** The round's language is fixed by the field name of the list's first header line
(`Állapot:` → Hungarian, `Status:` → English); the round files are written in the user's language.
The gate reads both forms: the header fields (`Állapot:` / `Status:`, `Forrás:` / `Source:`), the
five statuses (`Specifikáció alatt` / `In specification`, `Végrehajtásra kész` / `Ready for
implementation`, `Végrehajtás alatt` / `In implementation`, `Végrehajtás kész` / `Implementation
done`, `Master merge kész` / `Merged to main`; for the spec-kit rounds `Vázlat` / `Draft`), the
section titles (`Napló` / `Log`, `Kérdések` / `Questions`, `Döntések` / `Decisions`, `Dokumentáció`
/ `Documentation`, in the `-tasks.md` `Specifikáció` / `Specification` and `Végrehajtás` /
`Execution`), the open-question word (`nyitva` / `open`), the not-affected mark (`nem érintett` /
`not affected`) and the subject of the validating commit (`— validálva` / `— validated`).

Exit code: 0 = the gate passes, 1 = the gate is closed (`BLOCKED:`, the reason on stdout),
2 = usage error (`ERROR:`, on stderr).

REPOSITORY-MAINTAINER tool: it is NOT installed into the target project.
"""
import argparse
import difflib
import json
import re
import subprocess
import sys
from pathlib import Path

CYCLES_REL = "improvements/improvement-cycles"
SPECKIT_REL = "improvements/improvement-cycles/spec-kit-analysis/improvement-cycles"
SPECKIT_PROMPT = "improvements/improvement-cycles/spec-kit-analysis/prompt.md"
STATUS_SCRIPT = "improvements/scripts/improvement-status.py"

LIST_RE = re.compile(r"^improve-list(\d+(?:\.\d+)?)?\.md$")
BUGFIX_RE = re.compile(r"^bugfix-(\d{4}-\d{2}-\d{2})-([a-z0-9-]+?)\.md$")
SPECKIT_RE = re.compile(r"^improve-list-speckit-(\d{2})\.md$")
# Hungarian round vocabulary (`Állapot:`), read from the list next to its English pair
STATUS_RE = re.compile(r"^>\s*\*\*(?:Állapot|Status):\*\*[ \t]*`([^`]+)`")
# the round's language: the field name of the first header line (`Állapot:` → Hungarian, `Status:` →
# English); the gate reads both forms — the status, the section titles, the commit subjects and the
# open-question word
READY, RUNNING, DONE = "Ready for implementation", "In implementation", "Implementation done"
# Hungarian round vocabulary: the Hungarian statuses, read from the list, mapped to the English pair
STATUS_EN = {"Specifikáció alatt": "In specification", "Végrehajtásra kész": READY,
             "Végrehajtás alatt": RUNNING, "Végrehajtás kész": DONE,
             "Master merge kész": "Merged to main", "Vázlat": "Draft"}
# Hungarian round vocabulary: section titles, read from the list (both languages)
LOG_TITLE_RE = re.compile(r"\b(?:Napló|Log)\b")
QUESTIONS_TITLE_RE = re.compile(r"\b(?:Kérdések|Questions)\b")
SPEC_TITLE_RE = re.compile(r"\b(?:Specifikáció|Specification)\b")
EXEC_TITLE_RE = re.compile(r"\b(?:Végrehajtás|Execution)\b")
# an open question in the Questions section, in the round's language: in a Hungarian list the word
# `nyitva` (Hungarian round vocabulary, read from the list); in an English list `open` as the state
# cell of the table (`| open |`) or the last word of the line
OPEN_RE = {"hu": re.compile(r"\bnyitva\b"), "en": re.compile(r"\|\s*open\s*\||\bopen\s*$")}


def lang_of(path):
    """The round's language by the field name of the first header line: `Status:` → `en`, else `hu`."""
    for line in path.read_text(encoding="utf-8").splitlines()[:HEADER_LINES]:
        # Hungarian round vocabulary (`Állapot:`), read from the list
        m = re.match(r"^>\s*\*\*(Állapot|Status):\*\*", line)
        if m:
            return "en" if m.group(1) == "Status" else "hu"
    return "hu"


def canon(status):
    """The English form of the status: for the Hungarian and the English value alike."""
    return STATUS_EN.get(status, status)
TICK_RE = re.compile(r"^(\s*- \[)([ xX])(\].*)$")
HEADER_LINES = 12


class Closed(Exception):
    """The gate is closed — the message is the reason."""


class UsageError(Exception):
    pass


def git(root, *args, check=True):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise UsageError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r


# --- sequence number -------------------------------------------------------------------------

BRANCH_NUM_RE = re.compile(r"(?:^|/)(?:feature/)?improve-list(\d+(?:\.\d+)?)$")


def _num(text):
    parts = (text or "1").split(".")
    return (int(parts[0]), int(parts[1]) if len(parts) > 1 else None)


def numbers(root):
    """The taken sequence numbers: the lists in the working tree, the names of the local and remote
    branches (`improve-listNN[.M]`, `feature/improve-listNN`) and the `improvement-cycles/` lists on
    the branches — so the number of an unmerged round is not handed out again. Without git only the
    working tree counts."""
    out = set()
    for p in (root / CYCLES_REL).glob("improve-list*.md"):
        m = LIST_RE.match(p.name)
        if m:
            out.add(_num(m.group(1)))
    r = git(root, "for-each-ref", "--format=%(refname)", "refs/heads", "refs/remotes", check=False)
    if r.returncode != 0:
        return list(out)
    for ref in r.stdout.split():
        short = ref.split("/", 2)[2] if ref.count("/") >= 2 else ref
        m = BRANCH_NUM_RE.search(short)
        if m:
            out.add(_num(m.group(1)))
        ls = git(root, "ls-tree", "--name-only", ref, f"{CYCLES_REL}/", check=False)
        for name in ls.stdout.split():
            m = LIST_RE.match(Path(name).name)
            if m:
                out.add(_num(m.group(1)))
    return list(out)


def next_number(root, under=None):
    nums = numbers(root)
    if under is None:
        return str(max((n for n, _ in nums), default=0) + 1)
    if not re.fullmatch(r"\d+", under):
        raise UsageError(f"--under: an integer sequence number is needed (`{under}`); there is no deeper level (N.M.K)")
    n = int(under)
    subs = [m for k, m in nums if k == n and m is not None]
    return f"{n}.{max(subs, default=0) + 1}"


# --- the list and its pair ------------------------------------------------------------------

def resolve_list(root, arg):
    p = Path(arg)
    cands = []
    sk = re.fullmatch(r"(?:improve-)?(?:list-)?speckit-(\d{2})", arg)
    if p.suffix == ".md":
        cands += [p if p.is_absolute() else root / p, root / CYCLES_REL / p.name,
                  root / SPECKIT_REL / p.name]
    elif sk:
        cands.append(root / SPECKIT_REL / f"improve-list-speckit-{sk.group(1)}.md")
    else:
        num = arg[4:] if arg.startswith("list") else arg
        cands.append(root / CYCLES_REL / ("improve-list.md" if num == "1" else f"improve-list{num}.md"))
        cands.append(root / CYCLES_REL / f"{arg}.md")
    for c in cands:
        if c.is_file():
            if not (LIST_RE.match(c.name) or BUGFIX_RE.match(c.name) or SPECKIT_RE.match(c.name)):
                raise UsageError(f"`{c.name}` is not a round list (improve-listNN[.M].md, bugfix-<date>-<slug>.md "
                                 f"or improve-list-speckit-0N.md)")
            return c.resolve()
    raise UsageError(f"list not found: `{arg}` (searched in: {CYCLES_REL}/, {SPECKIT_REL}/)")


def is_speckit(path):
    return bool(SPECKIT_RE.match(path.name))


def short_name(path):
    """The list's name in the commit subjects: `improve-list21.1`, `bugfix-<slug>`, `list-speckit-0N`."""
    m = SPECKIT_RE.match(path.name)
    return f"list-speckit-{m.group(1)}" if m else path.stem


def validate_hint(path):
    """The next step when the list is not validated."""
    if is_speckit(path):
        return f"validation ({short_name(path)}) — the procedure: {SPECKIT_PROMPT}"
    return f"/asdev-validate-improvement {path.name}"


def tasks_of(path):
    return path.with_name(path.stem + "-tasks.md")


def status_of(path):
    for line in path.read_text(encoding="utf-8").splitlines()[:HEADER_LINES]:
        m = STATUS_RE.match(line)
        if m:
            return m.group(1)
    raise Closed(f"{path.name}: no machine-readable `Állapot:` / `Status:` line in the header")


def validation_subject_prefixes(path):
    """The start of the validating commit's subject: `docs: improve-list21.1 — validálva` (or
    `— validated`); for a bug-fix list `docs: bugfix-<slug> — validálva` (the full file stem is
    accepted too)."""
    # Hungarian commit-subject word, matched in the git log next to its English pair
    words = ("validálva", "validated")
    out = [f"docs: {path.stem} — {w}" for w in words]
    if is_speckit(path):
        out[:0] = [f"docs: {short_name(path)} — {w}" for w in words]
    m = BUGFIX_RE.match(path.name)
    if m:
        out[:0] = [f"docs: bugfix-{m.group(2)} — {w}" for w in words]
    return out


def sections(lines):
    """[(title, index of the first line, last+1)] by the `## ` headings."""
    heads = [(i, l[3:].strip()) for i, l in enumerate(lines) if l.startswith("## ")]
    out = []
    for k, (i, title) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        out.append((title, i, end))
    return out


def section_lines(lines, pred):
    out = []
    for title, i, end in sections(lines):
        if pred(title):
            out += lines[i + 1:end]
    return out


# --- the validating commit --------------------------------------------------------------------

def validating_commit(root, path):
    """(commit, {current path: path in the commit}) — the latest validating commit."""
    rel = path.relative_to(root).as_posix()
    prefixes = validation_subject_prefixes(path)
    prefix = prefixes[0]
    h = None
    for line in git(root, "log", "--format=%H%x09%s", "HEAD").stdout.splitlines():
        c, subj = line.split("\t", 1)
        if any(subj.startswith(p) and (len(subj) == len(p) or not subj[len(p)].isalnum())
               for p in prefixes):
            h = c
            break
    if h is None:
        raise Closed(f"{path.name}: no validating commit (`{prefix}…`) — "
                     f"first: {validate_hint(path)}")
    # the list's path in the validating commit: the first entry of its history (followed across
    # renames) that is an ancestor of the validating commit or the commit itself
    old_rel = None
    r = git(root, "log", "--follow", "--format=%x00%H", "--name-only", "--", rel)
    for chunk in r.stdout.split("\x00")[1:]:
        parts = chunk.split()
        if len(parts) >= 2 and git(root, "merge-base", "--is-ancestor", parts[0], h,
                                   check=False).returncode == 0:
            old_rel = parts[-1]
            break
    if old_rel is None:
        raise Closed(f"{rel}: did not exist in the validating commit (`{h[:7]}`)")
    paths = {rel: old_rel}
    t = tasks_of(path)
    if t.is_file():
        trel = t.relative_to(root).as_posix()
        old_t = old_rel[:-3] + "-tasks.md"
        paths[trel] = old_t
    return h, paths


def blob(root, commit, rel):
    r = git(root, "show", f"{commit}:{rel}", check=False)
    return r.stdout if r.returncode == 0 else None


def is_tick_change(a, b):
    ma, mb = TICK_RE.match(a), TICK_RE.match(b)
    return bool(ma and mb and ma.group(1) == mb.group(1) and ma.group(3) == mb.group(3)
                and ma.group(2) == " " and mb.group(2) in "xX")


def execution_only_diff(old, new):
    """Whether the difference is only a trace of the implementation: the status line, a tick, new
    lines of the Log section. Returns the description of the first difference not allowed, or None."""
    a, b = old.splitlines(), new.splitlines()
    napl = set()
    for title, i, end in sections(b):
        if LOG_TITLE_RE.search(title):
            napl.update(range(i + 1, end))
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        if op == "insert":
            for j in range(j1, j2):
                if j not in napl and b[j].strip():
                    return f"new line outside the Log section (line {j + 1}): {b[j][:80]}"
            continue
        if op == "delete":
            return f"deleted line (line {i1 + 1}): {a[i1][:80]}"
        # replace: paired line by line; an extra new line may only be in the Log
        for k in range(max(i2 - i1, j2 - j1)):
            x = a[i1 + k] if i1 + k < i2 else None
            y = b[j1 + k] if j1 + k < j2 else None
            if x is None:
                if (j1 + k) not in napl and y.strip():
                    return f"new line outside the Log section (line {j1 + k + 1}): {y[:80]}"
                continue
            if y is None:
                return f"deleted line (line {i1 + k + 1}): {x[:80]}"
            if STATUS_RE.match(x) and STATUS_RE.match(y):
                continue
            if is_tick_change(x, y):
                continue
            return f"changed line (line {j1 + k + 1}): {y[:80]}"
    return None


def open_questions(path):
    found = []
    t = tasks_of(path)
    if t.is_file():
        lines = t.read_text(encoding="utf-8").splitlines()
        for line in section_lines(lines, lambda s: s.startswith("B.") or bool(SPEC_TITLE_RE.search(s))):
            m = TICK_RE.match(line)
            if m and m.group(2) == " " and re.search(r"`Q\d+", line):
                found.append(f"{t.name}: open question — {line.strip()[:80]}")
    lines = path.read_text(encoding="utf-8").splitlines()
    for line in section_lines(lines, lambda s: bool(QUESTIONS_TITLE_RE.search(s))):
        if OPEN_RE[lang_of(path)].search(line):
            found.append(f"{path.name}: open question in the Kérdések / Questions section — {line.strip()[:80]}")
    return found


# --- gates ------------------------------------------------------------------------------

# Hungarian round vocabulary (`Forrás:`), read from the list next to its English pair
SOURCE_RE = re.compile(r"^>\s*\*\*(?:Forrás|Source):\*\*[ \t]*(.*)$")
ISSUE_URL_RE = re.compile(r"^https://github\.com/[\w.-]+/[\w.-]+/issues/\d+$")


def issues(root, path):
    """The issue URLs of the `Forrás:` / `Source:` line of the list's header (one per line)."""
    for line in path.read_text(encoding="utf-8").splitlines()[:HEADER_LINES]:
        m = SOURCE_RE.match(line)
        if not m:
            continue
        items = [x.strip() for x in m.group(1).split(",") if x.strip()]
        bad = [x for x in items if not ISSUE_URL_RE.match(x)]
        if bad:
            raise Closed(f"an item of the `Forrás:` / `Source:` line is not a GitHub issue URL: {', '.join(bad)} "
                         f"(form: https://github.com/<owner>/<repo>/issues/<n>)")
        return "\n".join(items)
    return ""


def _status_module():
    """`improvement-status.py` as a module (importlib, because of the hyphenated name) — the merge
    detection from one source."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("_improvement_status",
                                                  Path(__file__).resolve().parent / "improvement-status.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def release_issues(root, tag, main="main"):
    """The source issues of the rounds merged in the `<tag>..main` range: `<URL>\t<list>` lines."""
    if git(root, "rev-parse", "--verify", "--quiet", f"{tag}^{{commit}}", check=False).returncode != 0:
        raise UsageError(f"unknown tag: `{tag}`")
    st = _status_module()
    g = st.Git(root, main)
    out = []
    files = [p for _, _, p in st.list_files(root)] + [p for _, _, p in st.bugfix_files(root)] \
        + [p for _, _, p in st.speckit_files(root)]
    for path in files:
        header = st.parse_header(path, [st.DRAFT] + st.STATUSES if is_speckit(path) else st.STATUSES)
        if not header or header["status"] != st.MERGED or not header.get("branch"):
            continue
        tip = g.resolve(header["branch"])
        mc = g.first_main_containing(tip) if tip else None
        if mc is None or g.is_ancestor(mc, tag):
            continue
        urls = issues(root, path)
        out += [f"{u}\t{short_name(path)}" for u in urls.splitlines() if u]
    return "\n".join(out)



# --- the documentation of the decisions (`doc-check`, `can-implement`, `can-merge`) ------------

# Hungarian round vocabulary: section titles and the not-affected mark, read from the list (both languages)
DECISIONS_TITLE_RE = re.compile(r"\b(?:Döntések|Decisions)\b")
DOCS_TITLE_RE = re.compile(r"\b(?:Dokumentáció|Documentation)\b")
NOT_AFFECTED_RE = re.compile(r"nem érintett|not affected", re.IGNORECASE)
DECISION_HEAD_RE = re.compile(r"^- \*\*`([A-Z][A-Za-z]*\d*(?:\.\d+)?-D\d+)`")
DECISION_ID_RE = re.compile(r"\b([A-Z][A-Za-z]*\d*(?:\.\d+)?-)?D(\d+)\b")
# the rule holds for the lists still being written or executed; a closed round is the past
DOC_CHECK_STATUSES = ("In specification", READY, RUNNING)


def _table_rows(lines):
    """The cells of the Markdown table rows (header and separator left out)."""
    rows = []
    for line in lines:
        if not line.startswith("|") or re.match(r"^\|[\s:|-]+\|?\s*$", line):
            continue
        rows.append([c.strip() for c in line.strip().strip("|").split(" | ")])
    return rows[1:] if rows else []


def decision_ids(path):
    """The decision IDs of section 3, in order."""
    lines = path.read_text(encoding="utf-8").splitlines()
    return [m.group(1) for line in section_lines(lines, lambda t: bool(DECISIONS_TITLE_RE.search(t)))
            if (m := DECISION_HEAD_RE.match(line))]


def expand_decisions(cell):
    """The decision IDs a cell of the *Decision* column names: `L38-D7`–`L38-D11` is a range, a bare `D16` takes
    the prefix of the ID before it."""
    out, prefix, last = [], "", None
    pos = 0
    for m in DECISION_ID_RE.finditer(cell):
        prefix = m.group(1) or prefix
        num = int(m.group(2))
        between = cell[pos:m.start()]
        if last is not None and re.search(r"[–-]\s*`?\s*$", between) and num > last:
            out += [f"{prefix}D{k}" for k in range(last + 1, num + 1)]
        else:
            out.append(f"{prefix}D{num}")
        last, pos = num, m.end()
    return out


def doc_rows(path):
    """The rows of section 9: [(page cell, change cell, decision IDs)]."""
    lines = path.read_text(encoding="utf-8").splitlines()
    rows = _table_rows(section_lines(lines, lambda t: bool(DOCS_TITLE_RE.search(t))))
    return [(r[0], " ".join(r[1:-1]), expand_decisions(r[-1])) for r in rows if len(r) >= 3]


def doc_check(root, path):
    """`doc-check`: every decision of section 3 has a row in section 9 (a range counts)."""
    if canon(status_of(path)) not in DOC_CHECK_STATUSES:
        return f"OK: {path.name} — `{status_of(path)}`: a closed round, the documentation rule is not measured"
    have = {d for _page, _change, ids in doc_rows(path) for d in ids}
    missing = [d for d in decision_ids(path) if d not in have]
    if missing:
        raise Closed(f"{path.name}: decisions without a row in the documentation section: {', '.join(missing)} — "
                     "write the row from a grep measure (or a `measured: not affected` row naming the decision)")
    return f"OK: {path.name} — every decision ({len(decision_ids(path))}) has a documentation row"


def _page_tokens(cell):
    """The pages a cell of the *Page* column names: the backticked tokens, `{hu,en}` expanded to both trees, a
    `:<line>` suffix left out; a bare line reference (`:207`) is not a page."""
    out = []
    for tok in re.findall(r"`([^`]+)`", cell):
        tok = re.sub(r":[\d–-]+$", "", tok.strip())
        if not tok or tok.startswith(":") or " " in tok:
            continue
        out += [tok.replace("{hu,en}", lang) for lang in ("hu", "en")] if "{hu,en}" in tok else [tok]
    return out


def _matches(tok, path):
    return path == tok or path.startswith(tok.rstrip("/") + "/") or path.endswith("/" + tok) \
        or f"/{tok}/" in f"/{path}"


def undocumented_pages(root, path, base):
    """The pages of the affected rows of section 9 that did not change in the round's diff (`base...HEAD`):
    [(page, decisions)]. A token that names no tracked file is not a page (a section name, a script name)."""
    tracked = git(root, "ls-files").stdout.splitlines()
    changed = git(root, "diff", "--name-only", f"{base}...HEAD").stdout.splitlines()
    out = []
    for page, change, ids in doc_rows(path):
        if NOT_AFFECTED_RE.search(change) or NOT_AFFECTED_RE.search(page):
            continue
        for tok in _page_tokens(page):
            if not any(_matches(tok, p) for p in tracked):
                continue
            if not any(_matches(tok, p) for p in changed):
                out.append((tok, ids))
    return out


def can_implement(root, path):
    st = status_of(path)
    if canon(st) not in (READY, RUNNING):
        raise Closed(f"{path.name}: the status is `{st}` — the implementation starts only on a "
                     f"`{READY}` list (or, after an interruption, an `{RUNNING}` one); "
                     f"first: {validate_hint(path)}")
    doc_check(root, path)
    commit, paths = validating_commit(root, path)
    short = git(root, "rev-parse", "--short=7", commit).stdout.strip()
    for rel, old_rel in paths.items():
        old = blob(root, commit, old_rel)
        cur_path = root / rel
        if old is None:
            raise Closed(f"{rel}: did not exist in the validating commit (`{short}`)")
        new = cur_path.read_text(encoding="utf-8")
        if old == new:
            continue
        if canon(st) == READY:
            raise Closed(f"{rel}: changed since the validating commit (`{short}`) — "
                         f"validate it again: {validate_hint(path)}")
        why = execution_only_diff(old, new)
        if why:
            raise Closed(f"{rel}: since the validating commit (`{short}`) more than traces of the "
                         f"implementation changed — {why}; validate it again: {validate_hint(path)}")
    q = open_questions(path)
    if q:
        raise Closed("open question:\n  " + "\n  ".join(q))
    return f"OK: {path.name} — `{st}`, validated: `{short}`"


def can_merge(root, path):
    st = status_of(path)
    if canon(st) != DONE:
        what = "closed" if is_speckit(path) else "merged"
        raise Closed(f"{path.name}: the status is `{st}` — only an `{DONE}` round can be {what}")
    t = tasks_of(path)
    if not t.is_file():
        raise Closed(f"{t.name} is missing")
    lines = t.read_text(encoding="utf-8").splitlines()
    ticks = [TICK_RE.match(l) for l in section_lines(lines, lambda s: bool(EXEC_TITLE_RE.search(s)))]
    ticks = [m for m in ticks if m]
    if not ticks:
        raise Closed(f"{t.name}: no Végrehajtás / Execution section with tickable items")
    open_ = [m.group(0).strip() for m in ticks if m.group(2) == " "]
    if open_:
        raise Closed(f"{t.name}: {len(open_)} open item(s) in the Végrehajtás / Execution section — "
                     + "; ".join(o[:60] for o in open_[:5]))
    r = subprocess.run([sys.executable, str(root / STATUS_SCRIPT), "--root", str(root), "--check"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise Closed("the status table is not up to date: " + (r.stdout + r.stderr).strip())
    pages = undocumented_pages(root, path, round_base(root))
    if pages:
        raise Closed("documentation rows whose page did not change in the round's diff: "
                     + "; ".join(f"`{tok}` ({', '.join(ids) or '—'})" for tok, ids in pages)
                     + " — write the page, or mark the row `measured: not affected`")
    run = green_test_run(root, path)
    return (f"OK: {path.name} — `{st}`, all {len(ticks)} items of the Execution section ticked, the table "
            f"is up to date, green framework test: {run}")


PLAN_TYPE_RE = re.compile(r"^```framework-test[ \t]*\n(?:.*\n)*?type:[ \t]*([a-z0-9]+)[ \t]*$", re.MULTILINE)


def plan_type(path):
    """The list's test plan: the `type:` of the ```` ```framework-test ```` block — `targeted`
    (default) or `e2e`; the old `auto` is read as `targeted`."""
    m = PLAN_TYPE_RE.search(path.read_text(encoding="utf-8"))
    t = m.group(1) if m else "targeted"
    return "targeted" if t == "auto" else t


def round_base(root):
    """The round's starting commit: the merge base of `HEAD` and `main` (or `origin/main`)."""
    for main in ("main", "origin/main"):
        r = subprocess.run(["git", "merge-base", "HEAD", main], cwd=root, capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip()
    return ""


def green_test_run(root, path):
    """The latest green framework-test run for this list, by the plan's type, that is valid for
    the branch's current state."""
    want = plan_type(path)
    base = round_base(root)
    own = {str(p.relative_to(root)) for p in (path, tasks_of(path),
                                               path.with_name(path.stem + "-validation.md"))}
    own.add("improvements/improvement-status.md")
    results = root / "tests" / "results"
    reasons = []
    for summary in sorted(results.glob("*/summary.json"), reverse=True) if results.is_dir() else []:
        try:
            data = json.loads(summary.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        plan = data.get("plan") or {}
        if Path(plan.get("path") or "").name != path.name:
            continue
        name = summary.parent.name
        if data.get("exit_code") != 0 or not data.get("valid_for_closure", True):
            reasons.append(f"{name}: not green, or a narrowed (`dev`) run")
            continue
        targeted = data.get("targeted") or {}
        if not targeted:
            reasons.append(f"{name}: `{data.get('type')}` run — not a targeted run (a round closes with "
                           f"`--auto`, the targeted run)")
            continue
        if want == "e2e" and "E2E" not in (data.get("layers") or []):
            reasons.append(f"{name}: targeted run without the end-to-end run — the plan is `type: e2e`")
            continue
        if base and targeted.get("base") != base:
            reasons.append(f"{name}: its base (`{(targeted.get('base') or '')[:7]}`) is not the round's "
                           f"starting commit (`{base[:7]}`)")
            continue
        commit = data.get("commit") or ""
        anc = subprocess.run(["git", "merge-base", "--is-ancestor", commit, "HEAD"], cwd=root,
                             capture_output=True, text=True)
        if not commit or anc.returncode != 0:
            reasons.append(f"{name}: the run's commit (`{commit[:7]}`) is not an ancestor of the branch tip")
            continue
        diff = subprocess.run(["git", "diff", "--name-only", commit, "HEAD"], cwd=root,
                              capture_output=True, text=True).stdout.split()
        other = sorted(set(diff) - own)
        dirty = sorted(set(data.get("dirty") or []) - own)
        if other or dirty:
            reasons.append(f"{name}: other files changed since (or were dirty at the time of the run) — "
                           + ", ".join((other + dirty)[:5]))
            continue
        return f"`tests/results/{name}` (`{commit[:7]}`)"
    hint = ("; ".join(reasons[:3]) + " — ") if reasons else ""
    raise Closed(f"{hint}no green framework-test run for this list on the branch's current state; run: "
                 f"python3 tests/run-framework-test.py --auto --plan "
                 f"{path.relative_to(root).as_posix()}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]),
                    help="the repository root (default: from the script's location)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    nn = sub.add_parser("next-number", help="the next main sequence number",
                        description="The next main sequence number (or, with --under, the next free sub-number).")
    nn.add_argument("--under", metavar="N", help="the next free sub-number under N (N.M)")
    helps = {"can-implement": "whether the implementation may start (or continue)",
             "can-merge": "whether the round may be merged",
             "issues": "the source issue URLs of the list's header",
             "doc-check": "whether every decision has a documentation row"}
    for name, text in helps.items():
        sub.add_parser(name, help=text, description=text[0].upper() + text[1:] + ".").add_argument(
            "list", help="path, file name or short name of the round list (e.g. list38)")
    sub.add_parser("release-issues", help="the source issues of the rounds merged since a tag",
                   description="The source issues of the rounds merged in the <tag>..main range.").add_argument(
        "tag", help="the release tag, e.g. v2.0.0")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    try:
        if args.cmd == "next-number":
            print(next_number(root, args.under))
            return 0
        if args.cmd == "release-issues":
            out = release_issues(root, args.tag)
            if out:
                print(out)
            return 0
        path = resolve_list(root, args.list)
        fn = {"can-implement": can_implement, "can-merge": can_merge, "issues": issues,
              "doc-check": doc_check}[args.cmd]
        out = fn(root, path)
        if out:
            print(out)
        return 0
    except Closed as e:
        print(f"BLOCKED: {e}")
        return 1
    except UsageError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
