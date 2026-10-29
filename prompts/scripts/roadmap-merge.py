#!/usr/bin/env python3
"""A `specs/roadmap.md` ütközésének feloldása két párhuzamos ciklus beolvasztásakor.

Két, külön branch-en futó ciklus ugyanazt a roadmapot írja: mindkettő felveszi a
saját ciklus-szakaszát, kipipál tételeket (`[ ]` → `[x]`), `TMP-NN` sort fűz a
kivezetési táblához, és a lezáráskor `✅`-t tesz a címsora mögé. A `main`
beolvasztása a ciklus branch-ébe ezért ezen a fájlon rendszerint ütközik — pedig a
két oldal változásai szakaszonként összefésülhetők. Ez a script ezt végzi el, és
CSAK a roadmapot érinti; minden más ütköző fájl a hívóé marad.

A dokumentum szakaszokra bomlik: bevezető + a ciklus-címsorok szintjén (és fölötte)
álló címsorok szakaszai; a szakaszokon belül az alcímsorok alszakaszai. Szakaszonként:

  - csak az egyik oldalon létező (új) szakasz → átvéve; a mi sorrendünk marad, a
    másik oldal új szakasza a másik oldalon előtte álló közös szakasz után kerül;
  - a csak egy záró ` ✅`-ben eltérő címsor → a `✅`-s alak marad;
  - ha csak az egyik oldal változtatott a szakaszon → az az oldal;
  - kipipálás: az egyik oldalon `- [ ] X`, a másikon `- [x] X…` (akár ` → jegyzet`
    taggal), miközben az előbbi oldal a bázishoz képest nem nyúlt hozzá → a kipipált;
  - a bemeneti szakaszok (`Input from prev cycle`, `Input for future cycles`) és a
    kivezetési tábla: a tételek / sorok uniója (listaelem a szövege, táblasor a
    `TMP-NN` azonosítója szerint), a bázis sorrendjében, utána az új tételek
    (előbb a mieink, aztán a másik oldaléi);
  - ha mindkét oldal ugyanazt a szakaszt érdemben, eltérően írta át → nem
    találgatunk: exit 1, a szakasz(ok) címsorával.

Átszámozás után (`/as-add-cycle-before-current`, `cycle-renumber.py`) a három változat más
számozással állhat: a `specs/renumber-log.md` napló minden ágon ugyanannak a sorozatnak egy
előtagja. Az összefésülés előtt minden változat címsorait (és a rájuk mutató hivatkozásokat) a
napló rajta még nem szereplő sorai szerint toljuk el, sorszám szerint növekvő sorrendben — utána a
szám szerinti párosítás helyes. Git módban a napló a közös ősből, a `HEAD`-ből és a
`MERGE_HEAD`-ből olvasódik; explicit módban a `--base-log/--ours-log/--theirs-log` adja.

  exit 0 — a roadmap összefésülve (git módban a munkafába írva és `git add`-olva),
           vagy nincs mit összefésülni
  exit 1 — valódi ütközés; a fájl érintetlen
  exit 2 — használati hiba / nem roadmap alakú fájl (nincs ciklus-címsor) /
           hiányzó git-fokozat

Használat (a projekt gyökeréből):

    # ütköző `git merge` közben (ours = a ciklus branch-e, theirs = a main):
    python3 <platform-scripts-mappa>/roadmap-merge.py [--file specs/roadmap.md] [--dry-run]

    # explicit fájlokkal (tesztekhez):
    python3 <platform-scripts-mappa>/roadmap-merge.py --base B --ours O --theirs T --out OUT [--dry-run]
        [--base-log BL --ours-log OL --theirs-log TL]
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

_MSG = {
    "hu": {
        "nothing": "· a(z) {file} nincs ütközésben — nincs mit összefésülni",
        "no_stage": "HIBA: a(z) {file} {stage}. git-fokozata hiányzik (git show :{stage}:{file})",
        "not_git": "HIBA: a git hívás nem sikerült: {err}",
        "not_roadmap": "HIBA: nem roadmap alakú fájl — nincs benne ciklus-címsor ({which})",
        "read_err": "HIBA: a fájl nem olvasható: {err}",
        "conflict": "ÜTKÖZÉS: mindkét oldal eltérően írta át ugyanazt a szakaszt — kézi feloldás kell:",
        "untouched": "A roadmap fájl érintetlen maradt.",
        "done_git": "✓ a(z) {file} összefésülve és a merge-be véve (git add)",
        "done_out": "✓ összefésülve: {out}",
        "args": "HIBA: vagy a --file (git mód), vagy a --base/--ours/--theirs/--out négyes kell",
    },
    "en": {
        "nothing": "· {file} is not in conflict — nothing to merge",
        "no_stage": "ERROR: stage {stage} of {file} is missing (git show :{stage}:{file})",
        "not_git": "ERROR: the git call failed: {err}",
        "not_roadmap": "ERROR: not a roadmap-shaped file — it has no cycle heading ({which})",
        "read_err": "ERROR: the file cannot be read: {err}",
        "conflict": "CONFLICT: both sides changed the same section differently — resolve it by hand:",
        "untouched": "The roadmap file was left untouched.",
        "done_git": "✓ {file} merged and staged (git add)",
        "done_out": "✓ merged: {out}",
        "args": "ERROR: either --file (git mode) or all of --base/--ours/--theirs/--out is needed",
    },
}


def _lang():
    try:
        from lang_keys import load_keys
        return load_keys().get("lang") or "hu"
    except (ImportError, SystemExit):
        return "hu"


def msg(key, **kw):
    return _MSG.get(_lang(), _MSG["hu"])[key].format(**kw)


def _union_names():
    """A bemeneti szakaszok és a kivezetési tábla címsor-szövegei (a projekt nyelvén)."""
    names = []
    try:
        from lang_keys import sec
        for key in ("roadmap_input_from_prev", "roadmap_input_future", "roadmap_removal_items"):
            try:
                names.append(sec(key))
            except SystemExit:
                pass
    except ImportError:
        pass
    return names or ["Input from prev cycle", "Input for future cycles"]


HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
CYCLE_RE = re.compile(r"cycle[-\s]*\d+", re.IGNORECASE)


def _cycle_id(heading):
    """A ciklus-szakasz címsorának azonosítója számsorként (`cycle_ids`), vagy None."""
    try:
        from cycle_ids import heading_id
    except ImportError:
        return None
    return heading_id(heading.strip() if heading.lstrip().startswith("#") else "## " + heading.strip())
CHECK_RE = re.compile(r"^(\s*[-*+]\s+)\[([ xX])\](\s+)(.*)$")
LIST_RE = re.compile(r"^[-*+]\s+")
TMP_ROW_RE = re.compile(r"^\s*\|[^|]*?\b(TMP-\d+)\b")
CLOSED = "✅"


class Conflict(Exception):
    pass


# --- tagolás -----------------------------------------------------------------

def _headings(lines):
    """[(index, szint, szöveg)] — a kódblokkon belüli `#` sor nem címsor."""
    out, fence = [], False
    for i, line in enumerate(lines):
        if FENCE_RE.match(line):
            fence = not fence
            continue
        if fence:
            continue
        m = HEADING_RE.match(line)
        if m:
            out.append((i, len(m.group(1)), m.group(2)))
    return out


def cycle_level(lines):
    """A ciklus-címsorok (legmagasabb) szintje, vagy None, ha nincs ciklus-címsor."""
    levels = [lvl for _, lvl, txt in _headings(lines) if CYCLE_RE.search(txt)]
    return min(levels) if levels else None


def _strip_blank_tail(lines):
    lines = list(lines)
    while lines and not lines[-1].strip():
        lines.pop()
    return lines


def _norm_heading(text):
    t = text.rstrip()
    while t.endswith(CLOSED):
        t = t[: -len(CLOSED)].rstrip()
    return t


def split(lines, max_level=None):
    """(bevezető sorai, [(kulcs, címsor-sor, törzs-sorai)]) — a `max_level`-nél nem
    mélyebb címsoroknál (None: bármely címsornál) vág."""
    cuts = [(i, txt) for i, lvl, txt in _headings(lines) if max_level is None or lvl <= max_level]
    lead_end = cuts[0][0] if cuts else len(lines)
    chunks, seen = [], {}
    for n, (i, txt) in enumerate(cuts):
        end = cuts[n + 1][0] if n + 1 < len(cuts) else len(lines)
        level = len(HEADING_RE.match(lines[i]).group(1))
        base_key = (level, _norm_heading(txt))
        occ = seen.get(base_key, 0)
        seen[base_key] = occ + 1
        chunks.append(((base_key, occ), lines[i], _strip_blank_tail(lines[i + 1:end])))
    return _strip_blank_tail(lines[:lead_end]), chunks


# --- a levél-szintű (cím nélküli szövegtest) összefésülés ---------------------------

def _item_key(line, mode):
    if mode == "union":
        m = TMP_ROW_RE.match(line)
        if m:
            return ("tmp", m.group(1))
        if LIST_RE.match(line):
            m = CHECK_RE.match(line)
            text = m.group(4) if m else LIST_RE.sub("", line)
            return ("li", text.split(" → ")[0].rstrip())
        return None
    m = CHECK_RE.match(line)
    if m:
        return ("cb", m.group(1).strip(), m.group(4).split(" → ")[0].rstrip())
    return None


def _elements(lines, mode):
    """[("text", sor) | ("item", kulcs, (sorok...))] — a union módban a tételhez
    tartoznak az utána álló, behúzott folytatósorok is."""
    els, seen, i = [], {}, 0
    while i < len(lines):
        key = _item_key(lines[i], mode)
        if key is None:
            els.append(("text", lines[i]))
            i += 1
            continue
        block = [lines[i]]
        i += 1
        if mode == "union" and key[0] == "li":
            while i < len(lines) and lines[i].strip() and lines[i][:1] in " \t":
                block.append(lines[i])
                i += 1
        occ = seen.get(key, 0)
        seen[key] = occ + 1
        els.append(("item", (key, occ), tuple(block)))
    return els


def _is_tick(base, changed):
    """`- [ ] X` → `- [x] X` / `- [x] X → jegyzet` (a folytatósorok változatlanok)."""
    if base is None or changed is None or base[1:] != changed[1:]:
        return False
    mb, mc = CHECK_RE.match(base[0]), CHECK_RE.match(changed[0])
    if not mb or not mc or mb.group(2) != " " or mc.group(2) not in "xX":
        return False
    if mb.group(1) != mc.group(1):
        return False
    rest_b, rest_c = mb.group(4).rstrip(), mc.group(4).rstrip()
    return rest_c == rest_b or rest_c.startswith(rest_b + " → ")


def merge_leaf(b, o, t, mode):
    if o == t:
        return o
    if o == b:
        return t
    if t == b:
        return o
    eb, eo, et = (_elements(x, mode) for x in (b, o, t))
    skel = lambda els: [e[1] for e in els if e[0] == "text"]
    sb, so, st = skel(eb), skel(eo), skel(et)
    if so != sb and st != sb and so != st:
        raise Conflict()
    items = lambda els: {e[1]: e[2] for e in els if e[0] == "item"}
    ib, io, it = items(eb), items(eo), items(et)
    # az azonos vázváltozás (pl. mindkét oldal `---` elválasztót tett az új szakasza elé) nem ütközés
    real_o, real_t = so != sb and so != st, st != sb and st != so
    merged = {}
    for k in list(ib) + [k for k in io if k not in ib] + [k for k in it if k not in ib and k not in io]:
        vb, vo, vt = ib.get(k), io.get(k), it.get(k)
        if vo == vt:
            v = vo
        elif vo == vb:
            v = vt
            real_t = real_t or not _is_tick(vb, vt)
        elif vt == vb:
            v = vo
            real_o = real_o or not _is_tick(vb, vo)
        else:
            raise Conflict()
        merged[k] = v
    if mode == "strict" and real_o and real_t:
        raise Conflict()

    ours_scaffold = not (st != sb and so == sb)
    scaffold, other = (eo, et) if ours_scaffold else (et, eo)
    other_keys = {e[1] for e in other if e[0] == "item"}
    result = []          # [("text", sor) | ("item", kulcs)]
    for e in scaffold:
        if e[0] == "text":
            result.append(e)
        elif merged.get(e[1]) is not None:
            result.append(("item", e[1]))
    present = {e[1] for e in result if e[0] == "item"}

    def is_scaffold_new(e):
        return e[0] == "item" and e[1] not in ib and e[1] not in other_keys

    other_items = [e[1] for e in other if e[0] == "item"]
    for n, k in enumerate(other_items):
        if k in present or merged.get(k) is None:
            continue
        anchor = next((p for p in reversed(other_items[:n]) if p in present), None)
        follow = next((p for p in other_items[n + 1:] if p in present), None)
        if anchor is not None:
            pos = result.index(("item", anchor)) + 1
            if ours_scaffold:
                while pos < len(result) and is_scaffold_new(result[pos]):
                    pos += 1
        elif follow is not None:
            pos = result.index(("item", follow))
        else:
            item_pos = [i for i, e in enumerate(result) if e[0] == "item"]
            text_pos = [i for i, e in enumerate(result) if e[0] == "text" and e[1].strip()]
            pos = (item_pos[-1] + 1) if item_pos else (text_pos[-1] + 1 if text_pos else len(result))
        result.insert(pos, ("item", k))
        present.add(k)

    out = []
    for e in result:
        out.extend([e[1]] if e[0] == "text" else merged[e[1]])
    return out


# --- a szakaszok összefésülése ------------------------------------------------

def _merge_heading(hb, ho, ht):
    if ho == ht or ht == hb:
        h = ho
    elif ho == hb:
        h = ht
    else:
        h = ho
    if (CLOSED in ho or CLOSED in ht) and not h.rstrip().endswith(CLOSED):
        h = h.rstrip() + " " + CLOSED
    return h


def _mode_for(heading, parent_mode, union_names):
    if heading and any(n in heading for n in union_names):
        return "union"
    return parent_mode


def merge_chunks(cb, co, ct, merge_body, conflicts):
    """Címsoros szakaszok listáinak összefésülése; `merge_body(kulcs, címsor, b, o, t)`
    a törzseket fésüli. Az ütköző szakaszok címsora a `conflicts` listába kerül."""
    db, do, dt = ({k: (h, body) for k, h, body in c} for c in (cb, co, ct))
    merged = {}
    for k in list(do) + [k for k in dt if k not in do] + [k for k in db if k not in do and k not in dt]:
        b, o, t = db.get(k), do.get(k), dt.get(k)
        try:
            if o is None and t is None:
                continue
            if b is not None and (o is None or t is None):
                kept = o if o is not None else t
                if kept == b:
                    continue                      # az egyik oldal törölte, a másik nem nyúlt hozzá
                raise Conflict()
            if o is None or t is None:            # új szakasz, csak az egyik oldalon
                merged[k] = o if o is not None else t
                continue
            b = b if b is not None else (o[0], [])
            head = _merge_heading(b[0], o[0], t[0])
            merged[k] = (head, merge_body(k, head, b[1], o[1], t[1]))
        except Conflict:
            conflicts.append((o or t or b)[0].strip())
    order = [k for k, _, _ in co if k in merged]
    t_keys = [k for k, _, _ in ct]
    for n, k in enumerate(t_keys):
        if k in merged and k not in order:
            anchor = next((p for p in reversed(t_keys[:n]) if p in order), None)
            pos = order.index(anchor) + 1 if anchor is not None else 0
            cid = _cycle_id(merged[k][0])
            later = next((i for i, x in enumerate(order)
                          if (xid := _cycle_id(merged[x][0])) is not None and cid is not None and xid > cid), None)
            if later is not None:
                # a ciklusazonosító számsora szerinti hely (`cycle_ids`): egy beszúrt hibajavító
                # ciklus (`12.1`) az első nála nagyobb számú ciklus-szakasz elé kerül
                order.insert(later, k)
                continue
            if CYCLE_RE.search(merged[k][0]):
                # egy új ciklus-szakasz a mi oldalunk új ciklusai után, de a mi oldalunk új,
                # nem ciklus-szakasza (pl. `Input for future cycles`) ELÉ kerül
                while (pos < len(order) and order[pos] not in db
                       and CYCLE_RE.search(merged[order[pos]][0])):
                    pos += 1
            order.insert(pos, k)
    return [(k, merged[k][0], merged[k][1]) for k in order]


def _join(lead, chunks):
    out = list(lead)
    for _, head, body in chunks:
        if out:
            out.append("")
        out.append(head)
        out.extend(body)
    return out


def merge_documents(base, ours, theirs):
    """(összefésült szöveg, ütköző címsorok listája)."""
    lb, lo, lt = (x.splitlines() for x in (base, ours, theirs))
    levels = [lvl for lvl in (cycle_level(lo), cycle_level(lt), cycle_level(lb)) if lvl]
    level = min(levels)
    union_names = _union_names()
    conflicts = []

    def merge_sub(parent_mode):
        def merge_body(key, head, b, o, t):
            sb, so, st = split(b), split(o), split(t)
            try:
                lead = merge_leaf(sb[0], so[0], st[0], parent_mode)
            except Conflict:
                conflicts.append(head.strip())
                lead = so[0]

            def leaf_body(k, h, bb, oo, tt):
                return merge_leaf(bb, oo, tt, _mode_for(h, parent_mode, union_names))

            subs = merge_chunks(sb[1], so[1], st[1], leaf_body, conflicts)
            return _join(lead, subs)
        return merge_body

    def top_body(key, head, b, o, t):
        return merge_sub(_mode_for(head, "strict", union_names))(key, head, b, o, t)

    pb, po, pt = split(lb, level), split(lo, level), split(lt, level)
    try:
        pre = merge_leaf(pb[0], po[0], pt[0], "strict")
    except Conflict:
        conflicts.append("(preamble)")
        pre = po[0]
    chunks = merge_chunks(pb[1], po[1], pt[1], top_body, conflicts)
    return "\n".join(_join(pre, _separate_cycles(chunks))).rstrip("\n") + "\n", conflicts


def _separate_cycles(chunks):
    """Ha a roadmap a ciklus-szakaszokat `---` sorral választja el, a két oldalról
    egymás mellé került ciklus-szakaszok közé is kerüljön elválasztó."""
    is_cycle = [bool(CYCLE_RE.search(h)) for _, h, _ in chunks]
    ends_sep = lambda body: bool(body) and body[-1].strip() == "---"
    if not any(c and ends_sep(body) for c, (_, _, body) in zip(is_cycle, chunks)):
        return chunks
    out = []
    for n, (k, h, body) in enumerate(chunks):
        if is_cycle[n] and n + 1 < len(chunks) and is_cycle[n + 1] and not ends_sep(body):
            body = list(body) + ["", "---"]
        out.append((k, h, body))
    return out



# --- CLI -----------------------------------------------------------------------

def _git(*args):
    return subprocess.run(["git", *args], capture_output=True)


def _read_stage(stage, path):
    r = _git("show", f":{stage}:./{path}")
    if r.returncode != 0:
        return None
    return r.stdout.decode("utf-8")


def _git_text(*args):
    r = _git(*args)
    return r.stdout.decode("utf-8") if r.returncode == 0 else ""


def align_to_log(texts, logs):
    """A változatok felzárkóztatása a leghosszabb naplóhoz: mindegyik a rajta még nem szereplő
    napló-sorok szerint tolódik (`roadmap_ids.replay_log`)."""
    from cycle_ids import parse_log
    from roadmap_ids import replay_log
    parsed = [parse_log(t) for t in logs]
    full = max(parsed, key=len)
    if not full:
        return texts
    out = []
    for text, rows in zip(texts, parsed):
        have = {r["n"] for r in rows}
        out.append(replay_log(text, [r for r in full if r["n"] not in have]))
    return out


def main(argv):
    ap = argparse.ArgumentParser(prog="roadmap-merge.py", add_help=True)
    ap.add_argument("--base-log")
    ap.add_argument("--ours-log")
    ap.add_argument("--theirs-log")
    ap.add_argument("--file")
    ap.add_argument("--base")
    ap.add_argument("--ours")
    ap.add_argument("--theirs")
    ap.add_argument("--out")
    ap.add_argument("--dry-run", action="store_true")
    try:
        a = ap.parse_args(argv[1:])
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2

    explicit = [a.base, a.ours, a.theirs]
    git_mode = not any(explicit + [a.out])
    if not git_mode and (not all(explicit) or not (a.out or a.dry_run) or a.file):
        print(msg("args"), file=sys.stderr)
        return 2

    if git_mode:
        path = a.file or "specs/roadmap.md"
        r = _git("ls-files", "-u", "--", path)
        if r.returncode != 0:
            print(msg("not_git", err=r.stderr.decode(errors="replace").strip()), file=sys.stderr)
            return 2
        if not r.stdout.strip():
            print(msg("nothing", file=path))
            return 0
        texts = {}
        for stage in (1, 2, 3):
            texts[stage] = _read_stage(stage, path)
            if texts[stage] is None:
                print(msg("no_stage", stage=stage, file=path), file=sys.stderr)
                return 2
        base, ours, theirs = texts[1], texts[2], texts[3]
        from cycle_ids import LOG_REL
        mb = _git_text("merge-base", "HEAD", "MERGE_HEAD").strip()
        logs = [_git_text("show", f"{rev}:{LOG_REL}") if rev else "" for rev in (mb, "HEAD", "MERGE_HEAD")]
    else:
        try:
            base, ours, theirs = (Path(p).read_text(encoding="utf-8") for p in (a.base, a.ours, a.theirs))
            logs = [Path(p).read_text(encoding="utf-8") if p else ""
                    for p in (a.base_log, a.ours_log, a.theirs_log)]
        except OSError as exc:
            print(msg("read_err", err=exc), file=sys.stderr)
            return 2
    base, ours, theirs = align_to_log([base, ours, theirs], logs)

    for name, text in (("ours", ours), ("theirs", theirs)):
        if cycle_level(text.splitlines()) is None:
            print(msg("not_roadmap", which=name), file=sys.stderr)
            return 2

    merged, conflicts = merge_documents(base, ours, theirs)
    if conflicts:
        print(msg("conflict"), file=sys.stderr)
        for h in dict.fromkeys(conflicts):
            print(f"  - {h}", file=sys.stderr)
        print(msg("untouched"), file=sys.stderr)
        return 1

    if a.dry_run:
        sys.stdout.write(merged)
        return 0
    if git_mode:
        Path(path).write_text(merged, encoding="utf-8")
        r = _git("add", "--", path)
        if r.returncode != 0:
            print(msg("not_git", err=r.stderr.decode(errors="replace").strip()), file=sys.stderr)
            return 2
        print(msg("done_git", file=path))
    else:
        Path(a.out).write_text(merged, encoding="utf-8")
        print(msg("done_out", out=a.out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
