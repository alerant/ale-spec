#!/usr/bin/env python3
"""A roadmap ciklus-címsorai és a rájuk mutató hivatkozások — közös modul (a `cycle-open.py` és a
`cycle-renumber.py` olvassa), LLM nélkül.

  - `roadmap_segments()`: a `##` szintű szegmensek (bevezető, ciklus, törölt ciklusok, egyéb);
  - `apply_renumber()`: a tervezett tételek átszámozása a hivatkozásaikkal együtt (`cycle-open.py`);
  - `shift_roadmap()`: az elé szúrás eltolása — minden nem lezárt, egész számú ciklus a küszöbtől
    felfelé eggyel hátrébb, a hivatkozásaival együtt (`Előfeltétel:`, a `Kivezetési tételek`
    `cycle-NN` cellája, a mutatók); a lezárt (`✅`) és az alsorszámos nem;
  - `replay_log()`: egy roadmap felzárkóztatása a napló hiányzó sorai szerint.

Modul — a scriptek importálják; önállóan nem fut.
"""
import re

from cycle_ids import to_id

ENTRY_RE = re.compile(r"^##\s+(?:cycle|ciklus)[\s-]*0*(\d+(?:\.\d+)?)(?![\d.]\d)", re.IGNORECASE)
# A hivatkozás (`Cycle 07`, `cycle-07`, `Cycle 12.1`): a 3. csoport az egész rész, a 4. az
# alsorszám — az alsorszámos hivatkozás nem a `12`-é, és az átszámozás nem érinti.
REF_RE = re.compile(r"\b(cycle|ciklus)([ -])0*(\d+)(?:\.(\d+))?(?![\d.]\d)", re.IGNORECASE)


def ref_id(m):
    """Egy `REF_RE` találat azonosítója számsorként."""
    return (int(m.group(3)),) + ((int(m.group(4)),) if m.group(4) else ())
H2_RE = re.compile(r"^##\s+(.*?)\s*$")
DELETED_TITLES = ("Törölt ciklusok", "Deleted cycles")
DELETED_MARK = "DELETED"


def deleted_titles():
    try:
        from lang_keys import sec
        return set(DELETED_TITLES) | {sec("roadmap_deleted")}
    except Exception:          # noqa: BLE001 — a beégetett címek tartalékként működnek
        return set(DELETED_TITLES)


def deleted_title():
    """A törölt ciklusok szakaszának címe a projekt nyelvén."""
    try:
        from lang_keys import sec
        return sec("roadmap_deleted")
    except Exception:          # noqa: BLE001
        return DELETED_TITLES[0]


def roadmap_segments(text):
    """A roadmap `##` szintű szegmensei: [{kind, start, end, num, title}] — `kind`: `head` (az
    első `##` előtti rész), `cycle`, `deleted`, `other`. Egy szegmens a címsorától a következő
    `##` címsorig tart (az alszakaszaival); a kódblokkon belüli sor nem címsor."""
    lines = text.splitlines()
    segs, in_fence = [{"kind": "head", "start": 0, "num": None, "title": ""}], False
    titles = deleted_titles()
    for i, line in enumerate(lines):
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = H2_RE.match(line)
        if not m or line.startswith("###"):
            continue
        e = ENTRY_RE.match(line)
        if e:
            segs.append({"kind": "cycle", "start": i, "num": to_id(e.group(1)), "title": line.strip()})
        elif any(m.group(1).strip().lower() == t.lower() for t in titles):
            segs.append({"kind": "deleted", "start": i, "num": None, "title": line.strip()})
        else:
            segs.append({"kind": "other", "start": i, "num": None, "title": line.strip()})
    for a, b in zip(segs, segs[1:] + [None]):
        a["end"] = b["start"] if b else len(lines)
    return lines, segs


# Idézőjeles szakasz (`"…"`, `„…”`, `“…”`): egy külső dokumentum címe vagy szövege (például a
# roadmap `Tervezési bemenet` sorában az LLD egy fejezetcíme, `"Cycle 1 — Core"`) — nem a
# roadmap ciklusára mutat, az átszámozás nem írja át.
QUOTED_RE = re.compile(r'"[^"\n]*"|„[^”\n]*”|“[^”\n]*”')


def _is_cycle_ref(m):
    """Egy `REF_RE` találat a roadmap ciklusára mutat-e: a keret mindig két jeggyel ír (`Cycle 07`,
    `cycle-07`); az egyjegyű szám (`Cycle 1`, `cycle-1`) egy külső dokumentum számozása."""
    digits = m.group(0)[len(m.group(1)) + len(m.group(2)):].split(".", 1)[0]
    return len(digits) >= 2


def iter_refs(line):
    """A sor ciklus-hivatkozásai (`REF_RE` találatok): az idézőjeles szakaszon (`QUOTED_RE`) kívül,
    és csak a kétjegyűek (`_is_cycle_ref`) — az átszámozás és a roadmap-ellenőrzés ugyanezeket látja."""
    quoted = [(q.start(), q.end()) for q in QUOTED_RE.finditer(line)]
    for m in REF_RE.finditer(line):
        if _is_cycle_ref(m) and not any(a <= m.start() < b for a, b in quoted):
            yield m


# Többes számú felsorolás: `cycles 02 and 03`, `cycles 02, 03 or 04` — a lista minden kétjegyű száma a
# roadmap egy ciklusa (a `REF_RE` csak az egyes számú `cycle 02` alakot látja).
LIST_RE = re.compile(r"\b(cycles\s+)(\d{2}(?:\s*(?:,|and|or)\s*\d{2})+)", re.IGNORECASE)


def _renumber_refs(line, mapping):
    """A régi → új leképezés egy soron (`Cycle 07` → `Cycle 10`, `cycle-07` → `cycle-10`),
    két menetben (ideiglenes jelölővel), hogy a láncolt eltolás ne ütközzön. Az alsorszámos
    hivatkozás (`Cycle 12.1`) nem változik; a többes számú felsorolás (`cycles 02 and 03`, `LIST_RE`)
    minden száma igen; az idézőjeles szakasz (`QUOTED_RE`) és a nem kétjegyű,
    egyjegyű szám (`Cycle 1`, `cycle-1` — a keret mindig két jeggyel ír, ez egy külső dokumentum
    számozása) sem."""
    def tmp(m):
        n = int(m.group(3))
        if m.group(4) or n not in mapping or not _is_cycle_ref(m):
            return m.group(0)
        return f"{m.group(1)}{m.group(2)}\x00{mapping[n]}\x00"
    def listed(m):
        nums = re.sub(r"\b\d{2}\b", lambda d: f"\x00{mapping[int(d.group(0))]}\x00"
                      if int(d.group(0)) in mapping else d.group(0), m.group(2))
        return m.group(1) + nums

    def seg(text):
        return LIST_RE.sub(listed, REF_RE.sub(tmp, text))
    parts, last = [], 0
    for q in QUOTED_RE.finditer(line):
        parts += [seg(line[last:q.start()]), q.group(0)]
        last = q.end()
    line = "".join(parts) + seg(line[last:])
    return re.sub(r"\x00(\d+)\x00", lambda m: f"{int(m.group(1)):02d}", line)


def plan_renumber(state, base, first=None):
    """A tervezett tételek új számai: {régi: új}. A `first` (a `--planned`) kapja a `base`-t, a
    többi a fájlbeli sorrendjében folytatólagosan."""
    planned = [e["n"] for e in state["planned"]]
    if first is not None:
        planned = [first] + [n for n in planned if n != first]
    return {old: base + i for i, old in enumerate(planned)}


def apply_renumber(state, mapping, drop=None):
    """Az átszámozott roadmap szövege: a tervezett címsorok és a rájuk mutató hivatkozások a
    leképezés szerint (a törölt szakasz kivételével), a ciklus-blokkok a számuk sorrendjében; a
    `drop` számú tervezett blokk kimarad."""
    lines, segs = state["lines"], state["segments"]
    blocks = {}
    for seg in segs:
        body = lines[seg["start"]:seg["end"]]
        if seg["kind"] != "deleted":
            body = [_renumber_refs(l, mapping) for l in body]
        while body and not body[-1].strip():
            body.pop()
        blocks[id(seg)] = body
    # A blokkok közti `---` elválasztó a helyhez tartozik, nem a blokkhoz: a fájl elrendezése
    # (melyik hely után áll elválasztó) a sorrend cseréje után is ugyanaz marad.
    def split_sep(body):
        body = list(body)
        sep = bool(body) and body[-1].strip() == "---"
        if sep:
            body.pop()
            while body and not body[-1].strip():
                body.pop()
        return body, sep
    cycles = [s for s in segs if s["kind"] == "cycle" and s["num"] != drop]

    def new_id(seg):
        n = seg["num"]
        return (mapping[n[0]],) if len(n) == 1 and n[0] in mapping else n
    ordered = iter(sorted(cycles, key=new_id))
    out = []
    for seg in segs:
        if seg["kind"] == "cycle":
            if seg["num"] == drop:
                continue
            _own, sep = split_sep(blocks[id(seg)])
            body, _ = split_sep(blocks[id(next(ordered))])
            body = body + (["", "---"] if sep else [])
        else:
            body = blocks[id(seg)]
        if body:
            out.append("\n".join(body))
    return "\n\n".join(out) + "\n"


def shift_roadmap(text, threshold, keep=()):
    """Az elé szúrás eltolása: a nem lezárt, egész számú, `threshold`-nál nem kisebb ciklusok
    címsora és a rájuk mutató hivatkozás (a törölt ciklusok szakasza kivételével) eggyel nő. A
    lezárt (`✅`) és az alsorszámos ciklus száma marad; a `keep` számai is (lásd `replay_log`). A
    blokkok sorrendje nem változik."""
    lines, segs = roadmap_segments(text)
    t = threshold[0] if isinstance(threshold, tuple) else int(threshold)
    closed = {s["num"][0] for s in segs if s["kind"] == "cycle" and len(s["num"]) == 1
              and "✅" in s["title"]}
    nums = {s["num"][0] for s in segs if s["kind"] == "cycle" and len(s["num"]) == 1}
    for i in range(len(lines)):
        for m in iter_refs(lines[i]):
            if not m.group(4):
                nums.add(int(m.group(3)))
    mapping = {n: n + 1 for n in nums if n >= t and n not in closed and n not in set(keep)}
    if not mapping:
        return text
    out = list(lines)
    for seg in segs:
        if seg["kind"] == "deleted":
            continue
        for i in range(seg["start"], seg["end"]):
            out[i] = _renumber_refs(out[i], mapping)
    return "\n".join(out) + ("\n" if text.endswith("\n") else "")


def replay_log(text, rows, keep=()):
    """A roadmap eltolása a napló megadott sorai szerint, sorszám szerint növekvő sorrendben. A
    `keep` számú ciklus nem tolódik: egy a napló sorai UTÁN nyitott ág saját ciklusa már az új
    számozással kapta a számát (a `cycle-open.py --next` minden ágat lát), csak a fő ágtól örökölt
    szakaszai maradtak el."""
    for row in sorted(rows, key=lambda r: r["n"]):
        if row.get("threshold"):
            text = shift_roadmap(text, row["threshold"], keep)
    return text
