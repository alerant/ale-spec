#!/usr/bin/env python3
"""A keret fejlesztési köreinek kapui: sorszám, végrehajtás és beolvasztás.

A fejlesztői skillek (`improvements/improvement-prompts/skills/asdev-*`) ezt hívják, hogy a
sorrendet ne a saját ítéletük, hanem egy mérés döntse el.

Alparancsok:
  next-number                 a következő fő sorszám (a legnagyobb egész sorszám + 1; a munkafa
                              listái mellett a helyi és távoli ágak neve és listái is számítanak)
  next-number --under N       az `N` alatt a következő szabad alsorszám (`N.M`), ugyanígy
  can-implement <lista>       indulhat-e (vagy folytatódhat-e) a végrehajtás
  can-merge <lista>           beolvasztható-e a kör
  issues <lista>              a kör forrás-issue-i: a fejléc `> **Forrás:**` sorának URL-jei
                              (soronként egy; sor nélkül üres kimenet)
  release-issues <címke>      a `<címke>..main` tartományban beolvasztott körök forrás-issue-i:
                              soronként `<URL>\t<lista>` (nincs ilyen kör: üres kimenet)

A `<lista>` lehet útvonal (`improvements/improvement-cycles/improve-list21.1.md`), fájlnév
(`improve-list21.1.md`, `bugfix-2026-10-10-slug.md`) vagy rövid név (`list21.1`, `21.1`).

A spec-kit átvétel körei (`list-speckit-0N`) külön mappában állnak
(`improvements/improvement-cycles/spec-kit-analysis/improvement-cycles/improve-list-speckit-0N.md`),
és nem a `/asdev-*` skillek, hanem a mappa `prompt.md`-je vezeti őket. A kapuk ugyanazok;
a rövid név `list-speckit-0N` (vagy `speckit-0N`), a commit-tárgyak `docs: list-speckit-0N — …`.
A `can-merge` itt a kör lezárhatóságát jelenti a közös `speckit-adoption` ágon. A `next-number`
ezeket a köröket nem számolja.

`can-implement`:
  - a fejléc `Végrehajtásra kész`, és a lista meg a `-tasks.md` a validáló commit óta nem
    változott (a validáló commit tárgya: `docs: improve-listNN — validálva…` vagy
    `docs: bugfix-<slug> — validálva…`); vagy
  - a fejléc `Végrehajtás alatt` (megszakadt végrehajtás), és a validáló commit óta a két
    fájlon csak a végrehajtás nyomai változtak: az `Állapot:` sor, `[ ]` → `[x]` pipák és a
    Napló szakasz új sorai;
  - és nincs nyitott kérdés: a `-tasks.md` B szakaszában nincs `[ ]` állapotú `` `Q…` `` sor,
    a lista Kérdések szakaszában nem áll a „nyitva” szó.
`can-merge`: a fejléc `Végrehajtás kész`, a `-tasks.md` Végrehajtás szakasza teljesen
pipálva, az `improvement-status.py --check` zöld, és a `tests/results/` alatt van egy zöld
**targeted** framework-test run (`tests/run-framework-test.py --auto`) for this list: the plan of
`summary.json` is this list; its `targeted` base is the round's starting commit (`git merge-base
HEAD main`), so it covers the round's whole diff; with a `type: e2e` plan the end-to-end run ran
too (the old `type: auto` reads as `targeted`); a full-matrix run (`--type auto`) does not close a
round; a futás commitja az ág csúcsának őse (vagy maga a csúcs), azóta csak a kör saját fájljai
változtak (a lista, a `-tasks.md`, a `-validation.md`, az állapot-tábla), és a futáskor a
munkafa tiszta volt, vagy csak ezek voltak piszkosak. A `tests/results/` gitignore-olt: a
kapu azon a gépen és klónban fut, ahol a végrehajtás.

`issues`: az első `HEADER_LINES` sorban keresi a `> **Forrás:** <URL>, <URL>…` sort (vesszővel
elválasztva); minden elemnek `https://github.com/<owner>/<repo>/issues/<n>` alakúnak kell lennie,
különben `ZÁR` (`exit 1`). Az `asdev-merge-and-release` ebből zárja az issue-kat a beolvasztáskor.

`release-issues`: a kiadási jegyzet „Fixed issues” szakaszához. A körök közül azok, amelyeknek
a fejléce `Master merge kész`, és a merge commitja (az első fő-ági commit, amely az ág csúcsát
tartalmazza — az `improvement-status.py` merge-felismerésével, egy forrásból) nincs benne a
`<címke>`-ben, de benne van a `main`-ben; ezek `Forrás:` sorának URL-jei, az `issues` szabályával
(hibás elem → `ZÁR`, `exit 1`). Ismeretlen címke → `exit 2`.

**Két nyelv.** A kör nyelvét a lista első fejlécsorának mezőneve rögzíti (`Állapot:` → magyar,
`Status:` → angol). A kapu mindkét alakot olvassa: a fejléc-mezőket (`Állapot:` / `Status:`,
`Forrás:` / `Source:`), az öt státuszt (`Specifikáció alatt` / `In specification`,
`Végrehajtásra kész` / `Ready for implementation`, `Végrehajtás alatt` / `In implementation`,
`Végrehajtás kész` / `Implementation done`, `Master merge kész` / `Merged to main`; a spec-kit
köröknél `Vázlat` / `Draft`), a szakaszcímeket (`Napló` / `Log`, `Kérdések` / `Questions`, a
`-tasks.md`-ben `Specifikáció` / `Specification` és `Végrehajtás` / `Execution`), a nyitott
kérdés szavát (`nyitva` / `open`) és a validáló commit tárgyát (`— validálva` / `— validated`).

Kilépő kód: 0 = a kapu átenged, 1 = a kapu zár (az ok a kimeneten), 2 = használati hiba.

REPÓ-KARBANTARTÓ eszköz: a célprojektbe NEM települ.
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
STATUS_RE = re.compile(r"^>\s*\*\*(?:Állapot|Status):\*\*[ \t]*`([^`]+)`")
# a kör nyelve: az első fejlécsor mezőneve (`Állapot:` → magyar, `Status:` → angol); a kapu
# mindkét alakot olvassa — a státuszt, a szakaszcímeket, a commit-tárgyakat és a kérdés szavát
READY, RUNNING, DONE = "Ready for implementation", "In implementation", "Implementation done"
STATUS_EN = {"Specifikáció alatt": "In specification", "Végrehajtásra kész": READY,
             "Végrehajtás alatt": RUNNING, "Végrehajtás kész": DONE,
             "Master merge kész": "Merged to main", "Vázlat": "Draft"}
LOG_TITLE_RE = re.compile(r"\b(?:Napló|Log)\b")
QUESTIONS_TITLE_RE = re.compile(r"\b(?:Kérdések|Questions)\b")
SPEC_TITLE_RE = re.compile(r"\b(?:Specifikáció|Specification)\b")
EXEC_TITLE_RE = re.compile(r"\b(?:Végrehajtás|Execution)\b")
# nyitott kérdés a Kérdések szakaszban, a kör nyelvén: magyar listában a „nyitva” szó; angol
# listában az `open` mint a táblázat állapot-cellája (`| open |`) vagy a sor utolsó szava
OPEN_RE = {"hu": re.compile(r"\bnyitva\b"), "en": re.compile(r"\|\s*open\s*\||\bopen\s*$")}


def lang_of(path):
    """A kör nyelve az első fejlécsor mezőneve szerint: `Status:` → `en`, különben `hu`."""
    for line in path.read_text(encoding="utf-8").splitlines()[:HEADER_LINES]:
        m = re.match(r"^>\s*\*\*(Állapot|Status):\*\*", line)
        if m:
            return "en" if m.group(1) == "Status" else "hu"
    return "hu"


def canon(status):
    """A státusz angol alakja: a magyar és az angol érték egyaránt."""
    return STATUS_EN.get(status, status)
TICK_RE = re.compile(r"^(\s*- \[)([ xX])(\].*)$")
HEADER_LINES = 12


class Closed(Exception):
    """A kapu zár — az üzenet az ok."""


class UsageError(Exception):
    pass


def git(root, *args, check=True):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise UsageError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r


# --- sorszám -------------------------------------------------------------------------

BRANCH_NUM_RE = re.compile(r"(?:^|/)(?:feature/)?improve-list(\d+(?:\.\d+)?)$")


def _num(text):
    parts = (text or "1").split(".")
    return (int(parts[0]), int(parts[1]) if len(parts) > 1 else None)


def numbers(root):
    """A foglalt sorszámok: a munkafa listái, a helyi és távoli ágak neve (`improve-listNN[.M]`,
    `feature/improve-listNN`) és az ágakon álló `improvement-cycles/` listák — így egy be nem
    olvasztott kör sorszáma sem adható ki újra. Git nélkül csak a munkafa számít."""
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
        raise UsageError(f"--under: egész sorszám kell (`{under}`); mélyebb szint (N.M.K) nincs")
    n = int(under)
    subs = [m for k, m in nums if k == n and m is not None]
    return f"{n}.{max(subs, default=0) + 1}"


# --- a lista és a párja ------------------------------------------------------------------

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
                raise UsageError(f"`{c.name}` nem kör-lista (improve-listNN[.M].md, bugfix-<dátum>-<slug>.md "
                                 f"vagy improve-list-speckit-0N.md)")
            return c.resolve()
    raise UsageError(f"a lista nem található: `{arg}` (a keresés helye: {CYCLES_REL}/, {SPECKIT_REL}/)")


def is_speckit(path):
    return bool(SPECKIT_RE.match(path.name))


def short_name(path):
    """A lista neve a commit-tárgyakban: `improve-list21.1`, `bugfix-<slug>`, `list-speckit-0N`."""
    m = SPECKIT_RE.match(path.name)
    return f"list-speckit-{m.group(1)}" if m else path.stem


def validate_hint(path):
    """A következő lépés, ha a lista nincs validálva."""
    if is_speckit(path):
        return f"validálás ({short_name(path)}) — a menet: {SPECKIT_PROMPT}"
    return f"/asdev-validate-improvement {path.name}"


def tasks_of(path):
    return path.with_name(path.stem + "-tasks.md")


def status_of(path):
    for line in path.read_text(encoding="utf-8").splitlines()[:HEADER_LINES]:
        m = STATUS_RE.match(line)
        if m:
            return m.group(1)
    raise Closed(f"{path.name}: nincs gépileg olvasható `Állapot:` / `Status:` sor a fejlécben")


def validation_subject_prefixes(path):
    """A validáló commit tárgyának eleje: `docs: improve-list21.1 — validálva`; hibajavító
    listánál `docs: bugfix-<slug> — validálva` (a teljes fájlnév-töve is elfogadott)."""
    words = ("validálva", "validated")
    out = [f"docs: {path.stem} — {w}" for w in words]
    if is_speckit(path):
        out[:0] = [f"docs: {short_name(path)} — {w}" for w in words]
    m = BUGFIX_RE.match(path.name)
    if m:
        out[:0] = [f"docs: bugfix-{m.group(2)} — {w}" for w in words]
    return out


def sections(lines):
    """[(cím, első sor indexe, utolsó+1)] a `## ` címsorok szerint."""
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


# --- a validáló commit --------------------------------------------------------------------

def validating_commit(root, path):
    """(commit, {jelenlegi útvonal: útvonal a commitban}) — a legutóbbi validáló commit."""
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
        raise Closed(f"{path.name}: nincs validáló commit (`{prefix}…`) — "
                     f"előbb: {validate_hint(path)}")
    # a lista útvonala a validáló commitban: a történetének (áthelyezésen át követve) első
    # olyan bejegyzése, amely a validáló commit őse vagy maga
    old_rel = None
    r = git(root, "log", "--follow", "--format=%x00%H", "--name-only", "--", rel)
    for chunk in r.stdout.split("\x00")[1:]:
        parts = chunk.split()
        if len(parts) >= 2 and git(root, "merge-base", "--is-ancestor", parts[0], h,
                                   check=False).returncode == 0:
            old_rel = parts[-1]
            break
    if old_rel is None:
        raise Closed(f"{rel}: a validáló commitban (`{h[:7]}`) nem létezett")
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
    """Az eltérés csak a végrehajtás nyoma-e: `Állapot:` sor, pipa, a Napló új sorai.
    Visszaad: az első nem megengedett eltérés leírása, vagy None."""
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
                    return f"új sor a Napló szakaszon kívül ({j + 1}. sor): {b[j][:80]}"
            continue
        if op == "delete":
            return f"törölt sor ({i1 + 1}. sor): {a[i1][:80]}"
        # replace: soronként párosítva; a többlet új sor csak a Naplóban lehet
        for k in range(max(i2 - i1, j2 - j1)):
            x = a[i1 + k] if i1 + k < i2 else None
            y = b[j1 + k] if j1 + k < j2 else None
            if x is None:
                if (j1 + k) not in napl and y.strip():
                    return f"új sor a Napló szakaszon kívül ({j1 + k + 1}. sor): {y[:80]}"
                continue
            if y is None:
                return f"törölt sor ({i1 + k + 1}. sor): {x[:80]}"
            if STATUS_RE.match(x) and STATUS_RE.match(y):
                continue
            if is_tick_change(x, y):
                continue
            return f"módosított sor ({j1 + k + 1}. sor): {y[:80]}"
    return None


def open_questions(path):
    found = []
    t = tasks_of(path)
    if t.is_file():
        lines = t.read_text(encoding="utf-8").splitlines()
        for line in section_lines(lines, lambda s: s.startswith("B.") or bool(SPEC_TITLE_RE.search(s))):
            m = TICK_RE.match(line)
            if m and m.group(2) == " " and re.search(r"`Q\d+", line):
                found.append(f"{t.name}: nyitott kérdés — {line.strip()[:80]}")
    lines = path.read_text(encoding="utf-8").splitlines()
    for line in section_lines(lines, lambda s: bool(QUESTIONS_TITLE_RE.search(s))):
        if OPEN_RE[lang_of(path)].search(line):
            found.append(f"{path.name}: a Kérdések / Questions szakaszban nyitott kérdés áll — {line.strip()[:80]}")
    return found


# --- kapuk ------------------------------------------------------------------------------

SOURCE_RE = re.compile(r"^>\s*\*\*(?:Forrás|Source):\*\*[ \t]*(.*)$")
ISSUE_URL_RE = re.compile(r"^https://github\.com/[\w.-]+/[\w.-]+/issues/\d+$")


def issues(root, path):
    """A lista fejlécének `Forrás:` sorából az issue-URL-ek (soronként egy)."""
    for line in path.read_text(encoding="utf-8").splitlines()[:HEADER_LINES]:
        m = SOURCE_RE.match(line)
        if not m:
            continue
        items = [x.strip() for x in m.group(1).split(",") if x.strip()]
        bad = [x for x in items if not ISSUE_URL_RE.match(x)]
        if bad:
            raise Closed(f"a `Forrás:` sor eleme nem GitHub-issue URL: {', '.join(bad)} "
                         f"(alak: https://github.com/<owner>/<repo>/issues/<n>)")
        return "\n".join(items)
    return ""


def _status_module():
    """Az `improvement-status.py` modulként (a kötőjeles név miatt importlib) — a merge-
    felismerés egy forrásból."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("_improvement_status",
                                                  Path(__file__).resolve().parent / "improvement-status.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def release_issues(root, tag, main="main"):
    """A `<tag>..main` tartományban beolvasztott körök forrás-issue-i: `<URL>\t<lista>` sorok."""
    if git(root, "rev-parse", "--verify", "--quiet", f"{tag}^{{commit}}", check=False).returncode != 0:
        raise UsageError(f"ismeretlen címke: `{tag}`")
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
        raise Closed(f"{path.name}: a státusz `{st}` — a végrehajtás csak `Végrehajtásra kész` "
                     f"(vagy megszakadás után `Végrehajtás alatt`) listán indul; "
                     f"előbb: {validate_hint(path)}")
    doc_check(root, path)
    commit, paths = validating_commit(root, path)
    short = git(root, "rev-parse", "--short=7", commit).stdout.strip()
    for rel, old_rel in paths.items():
        old = blob(root, commit, old_rel)
        cur_path = root / rel
        if old is None:
            raise Closed(f"{rel}: a validáló commitban (`{short}`) nem létezett")
        new = cur_path.read_text(encoding="utf-8")
        if old == new:
            continue
        if canon(st) == READY:
            raise Closed(f"{rel}: a validáló commit (`{short}`) óta változott — "
                         f"újra kell validálni: {validate_hint(path)}")
        why = execution_only_diff(old, new)
        if why:
            raise Closed(f"{rel}: a validáló commit (`{short}`) óta nem csak a végrehajtás nyomai "
                         f"változtak — {why}; újra kell validálni: {validate_hint(path)}")
    q = open_questions(path)
    if q:
        raise Closed("nyitott kérdés:\n  " + "\n  ".join(q))
    return f"OK: {path.name} — `{st}`, validálva: `{short}`"


def can_merge(root, path):
    st = status_of(path)
    if canon(st) != DONE:
        what = "lezárni" if is_speckit(path) else "beolvasztani"
        raise Closed(f"{path.name}: a státusz `{st}` — {what} csak `Végrehajtás kész` kört lehet")
    t = tasks_of(path)
    if not t.is_file():
        raise Closed(f"{t.name} hiányzik")
    lines = t.read_text(encoding="utf-8").splitlines()
    ticks = [TICK_RE.match(l) for l in section_lines(lines, lambda s: bool(EXEC_TITLE_RE.search(s)))]
    ticks = [m for m in ticks if m]
    if not ticks:
        raise Closed(f"{t.name}: nincs Végrehajtás szakasz pipálható tételekkel")
    open_ = [m.group(0).strip() for m in ticks if m.group(2) == " "]
    if open_:
        raise Closed(f"{t.name}: a Végrehajtás szakaszban {len(open_)} nyitott tétel — "
                     + "; ".join(o[:60] for o in open_[:5]))
    r = subprocess.run([sys.executable, str(root / STATUS_SCRIPT), "--root", str(root), "--check"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise Closed("az állapot-tábla nem naprakész: " + (r.stdout + r.stderr).strip())
    pages = undocumented_pages(root, path, round_base(root))
    if pages:
        raise Closed("documentation rows whose page did not change in the round's diff: "
                     + "; ".join(f"`{tok}` ({', '.join(ids) or '—'})" for tok, ids in pages)
                     + " — write the page, or mark the row `measured: not affected`")
    run = green_test_run(root, path)
    return (f"OK: {path.name} — `{st}`, a Végrehajtás szakasz {len(ticks)} tétele pipálva, a tábla naprakész, "
            f"zöld keret-teszt: {run}")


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
    """A legutóbbi zöld keret-teszt futás erre a listára, a terv típusa szerint, amely az ág
    mai állapotára érvényes."""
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
            reasons.append(f"{name}: nem zöld vagy szűkített (`dev`) futás")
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
            reasons.append(f"{name}: a futás commitja (`{commit[:7]}`) nem az ág csúcsának őse")
            continue
        diff = subprocess.run(["git", "diff", "--name-only", commit, "HEAD"], cwd=root,
                              capture_output=True, text=True).stdout.split()
        other = sorted(set(diff) - own)
        dirty = sorted(set(data.get("dirty") or []) - own)
        if other or dirty:
            reasons.append(f"{name}: azóta (vagy a futáskor piszkosan) más fájl is változott — "
                           + ", ".join((other + dirty)[:5]))
            continue
        return f"`tests/results/{name}` (`{commit[:7]}`)"
    hint = ("; ".join(reasons[:3]) + " — ") if reasons else ""
    raise Closed(f"{hint}nincs zöld keret-teszt futás erre a listára az ág mai állapotán; futtasd: "
                 f"python3 tests/run-framework-test.py --auto --plan "
                 f"{path.relative_to(root).as_posix()}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    sub = ap.add_subparsers(dest="cmd", required=True)
    nn = sub.add_parser("next-number")
    nn.add_argument("--under")
    for name in ("can-implement", "can-merge", "issues", "doc-check"):
        sub.add_parser(name).add_argument("list")
    sub.add_parser("release-issues").add_argument("tag")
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
        print(f"ZÁR: {e}")
        return 1
    except UsageError as e:
        print(f"HIBA: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
