#!/usr/bin/env python3
"""Írás-hatókör kapu — determinisztikusan, LLM nélkül.

Miért kell: egy tervezési fázis (spec, kód-terv, teszt-terv, tasks, és a `05`
javító ágensei) a ciklus mappáján kívül SEMMIT nem írhat — akkor sem, ha a
felhasználó kifejezetten kéri: a kérés a tervbe kerül, a végrehajtás a `06`
dolga. A fázis-záró commit csak a ciklus mappáját adja hozzá és csak azt
ellenőrzi, tehát egy mappán kívül átírt fájl commitolatlanul a munkafában
maradna, és később egy task-commitba keveredne. Ez a script a lemezről (git)
dolgozik, így egy `/clear` vagy egy megszakadás után is ugyanazt méri.

Két mód — egy eszköz, két hatókör:

  tervezési mód (alapértelmezett, `--phase <fázis-tag>`)
      A fázis SAJÁT változásait nézi:
        (a) a munkafa commitolatlan változásait (a nem követett fájlokat is,
            a `.gitignore`-oltakat nem), és
        (b) a ciklus ágának saját, NEM-merge commitjait az előző fázis-záró
            commit óta: `git log --no-merges <fő branch>..HEAD` — így a
            szinkronizáláskor behozott fő branch-commitok nem számítanak.
      Az előző fázis-záró commitot az üzenet tagje alapján keresi
      (`cycle-NN: <tag>` — a legújabb ilyen a saját commitok között; a
      `--since-tag` egy konkrét tagre szűkít), nem SHA szerint, így egy rebase
      után is megtalálja. Ha nincs ilyen commit, a teljes saját tartomány
      számít. A quick-flow ciklus (`cycle-NN_quick-flow_…` mappa) commitjai a
      `conventions.md` szerinti üzenetet viselik, tag nélkül: ott az előző
      fázis-záró commit a ciklus mappáját érintő legújabb saját commit.
      Engedélyezett: a ciklus mappáján belül bármi. A roadmap két kivétele, a
      `specs/roadmap.md`-ben csak a SAJÁT ciklus sora: (1) `--phase 02-spec` és
      a fix-módja (`--phase 05-analyze`, a `spec-fixer` a `TMP4`/`TMP5`
      tételeknél) — a `Kivezetési tételek` / `Removal items` táblában az a sor,
      amelynek létrehozó cellája a saját ciklus, és a tábla vázának első
      létrehozása; (2) `--phase quick-flow` — a saját ciklus `Cycle NN` fejléces
      bejegyzése. Bármely fázisnak megengedett még (3): egy ciklus-bejegyzés
      `Input from prev cycle` alszakaszába és a roadmap végi `Input for future
      cycles` szakaszba CSAK HOZZÁFŰZÉS (a meglévő tartalom változatlan elöl áll) —
      a következő ciklusnak szóló információ így azonnal a helyére kerül —, és egy
      meglévő tétel LEZÁRÁSA (`- [ ] <szöveg>` → `- [x] <szöveg> → <megjegyzés>`: a
      szöveg változatlan, csak a jelölés és a mögé írt megjegyzés új; a feldolgozó
      `02` így zárja a tételt). Más roadmap-változás tiltott. (4): BÁRMELY más
      ciklus `spec-input-for-upcoming.md`-jében egy meglévő tétel LEZÁRÁSA (ugyanaz
      a `[ ]` → `[x] … → <megjegyzés>` alak) — így zárja a forrás-tételt, aki
      átveszi (`01`, quick-flow) vagy feldolgozza (`02`); más változás abban a
      fájlban (szöveg-módosítás, új tétel), és más fájl a másik ciklus mappájában
      továbbra is tiltott.

  validálási mód (`--snapshot <fájl>` a javítás ELŐTT, `--compare <fájl>` UTÁNA)
      A javító kör változásait nézi, commit-logika nélkül: a pillanatkép a HEAD-et
      és a munkafa változott fájljainak tartalom-hash-ét rögzíti; az összevetés
      azt listázza, ami azóta változott (commitban vagy a munkafában), és ami a
      hatókörön kívül esik. A ciklus `spec.md`, `plan.md`, `tasks.md`,
      `spec-plan.md` fájlja és a drift-fájljai (`spec-drift-NN.md`,
      `plan-drift-NN.md`) írhatók — a mechanikus javítás és a jóváhagyott drift
      beépítése; hogy a változás mechanikus-e, azt a `contract-guard.py` szerkezeti
      összevetése dönti el, nem ez a kapu. A `specs/roadmap.md`-ben csak a (3)
      szerinti hozzáfűzés, más ciklus `spec-input-for-upcoming.md`-jében csak a (4)
      szerinti lezárás; a SAJÁT ciklus `spec-input-for-upcoming.md`-je a
      `--round-dir` mellett is hozzáfűzhető. Tiltott alapból: más ciklus mappája, a `conventions.md`, a
      `specs/test-conventions.md`, a `.ci/` mappa, a pipeline-fájlok
      (`.github/workflows/`, `azure-pipelines*.yml`, `.gitlab-ci.yml`, `Jenkinsfile`,
      `bitbucket-pipelines.yml`) és a `VERSION`. A `--round-dir <a kör mappája>`
      mellett a ciklus mappájában CSAK ez az egy mappa (és a fenti tervezési
      dokumentumok) írható — a többi kör, a
      riport, a számláló és minden más ciklus-fájl tiltott (a javító kör a saját
      kör-mappáján kívül a ciklus mappájához nem nyúl). A hívó a `--deny <glob>` és
      az `--allow <glob>` kapcsolóval bővít / szűkít: ha van `--allow`, ami
      egyikre sem illik, az is sértés.

Mindkét módban: `--keep <útvonal>` (ismételhető) — a felhasználó által sajátnak
mondott fájl, amely a további futásokban nem számít sértésnek.

Kimenet: tervezési módban egy `Alap:` sor (az előző fázis-záró commit, vagy ha
nincs, a fő branch elágazási pontja — a visszaállítás ehhez az állapothoz
igazodik: `git checkout <alap> -- <fájl>`, az ott nem létező fájl törlendő), egy
`VERDICT:` sor, utána a hatókörön kívüli útvonalak listája forrással (munkafa /
commit), soronként egy. Egy fájl, amelynek mai tartalma azonos az alapéval (pl.
mert visszaállították), nem számít változásnak.
  VERDICT: CLEAN     → nincs hatókörön kívüli változás
  VERDICT: OUTSIDE   → van; a fázis NEM commitol, a hívó fájlonként kérdez
                       (a script semmit nem állít vissza)

Kilépő kód: 0 = CLEAN · 1 = OUTSIDE · 2 = használati hiba (nincs git, nem
létező ciklusmappa, feloldhatatlan fő branch, hiányzó pillanatkép).

Használat:
  write-scope-check.py specs/cycle-03-orders --phase 03a-code-plan
  write-scope-check.py specs/cycle-03-orders --phase 02-spec
  write-scope-check.py specs/cycle-04_quick-flow_fix-x --phase quick-flow
  write-scope-check.py specs/cycle-03-orders --phase 05-analyze --keep notes.txt
  write-scope-check.py specs/cycle-03-orders --snapshot <kör-mappa>/scope-before.json
  write-scope-check.py specs/cycle-03-orders --compare <kör-mappa>/scope-before.json \\
      --round-dir <kör-mappa>
"""
import argparse
import fnmatch
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # a saját `__pycache__`-e ne legyen „változás”
from lang_keys import fld, load_keys, sec  # noqa: E402

ROADMAP = "specs/roadmap.md"
ROADMAP_PHASES = {"02-spec", "05-analyze", "quick-flow"}
CYCLE_NUM_RE = re.compile(r"cycle-0*(\d+)", re.IGNORECASE)
TABLE_ROW_RE = re.compile(r"^\s*\|")
TABLE_SEP_RE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
VALIDATE_DENY = ["conventions.md", "specs/test-conventions.md", ".ci/**", "VERSION", ".alespec-env/**",
                 ".alespec-hooks/**", "docs-generated/**",
                 ".github/workflows/**", "azure-pipelines*.yml", ".azure-pipelines/**",
                 ".gitlab-ci.yml", "Jenkinsfile", "bitbucket-pipelines.yml"]


# ── git ──────────────────────────────────────────────────────────────────────
def git(args, cwd, check_rc=True):
    try:
        out = subprocess.run(["git"] + args, cwd=cwd, capture_output=True, text=True,
                             encoding="utf-8", errors="replace", check=False)
    except FileNotFoundError:
        return None
    if check_rc and out.returncode != 0:
        return None
    return out.stdout


def ref_exists(ref, root):
    return git(["rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"], root) is not None


def main_branch_name(conventions):
    try:
        text = Path(conventions).read_text(encoding="utf-8")
    except OSError:
        return None
    rx = re.compile(r"^\s*[-*]?\s*\*\*" + re.escape(fld("f_main_branch")) + r":\*\*[ \t]*(.+)$")
    for line in text.splitlines():
        m = rx.match(line)
        if m:
            v = re.match(r"[\w./-]+", m.group(1).strip().strip("`").strip())
            return v.group(0) if v else None
    return None


def resolve_main(explicit, conventions, root):
    if explicit:
        cands = [f"origin/{explicit}", explicit] if not explicit.startswith("origin/") else [explicit]
    else:
        name = main_branch_name(conventions)
        cands = []
        for b in ([name] if name else []) + ["main", "master"]:
            cands += [f"origin/{b}", b]
    for ref in cands:
        if ref_exists(ref, root):
            return ref
    return None


def worktree_changes(root):
    """(útvonal, státusz) a munkafa minden változására — nem követett is."""
    out = git(["status", "--porcelain=v1", "-z", "-uall"], root)
    if out is None:
        return None
    items, parts, i = [], out.split("\0"), 0
    while i < len(parts):
        entry = parts[i]
        i += 1
        if len(entry) < 4:
            continue
        code, path = entry[:2], entry[3:]
        items.append((path, code.strip() or "M"))
        if code[0] in "RC" and i < len(parts):   # az eredeti név is változás
            items.append((parts[i], "R-"))
            i += 1
    return items


def commit_files(sha, root):
    out = git(["diff-tree", "--no-commit-id", "--name-only", "-r", "-z", "--root", sha], root) or ""
    return [p for p in out.split("\0") if p]


def file_at(rev, path, root):
    if rev is None:
        return ""
    out = git(["show", f"{rev}:{path}"], root)
    return out if out is not None else ""


def worktree_text(path, root):
    p = Path(root) / path
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def content_hash(path, root):
    p = Path(root) / path
    if not p.exists():
        return None
    if p.is_dir():
        return "dir"
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ── útvonal-osztályozás ──────────────────────────────────────────────────────
def noise(path):
    """Python bájtkód-gyorsítótár — sosem a fázis írása."""
    return "__pycache__/" in path or path.endswith(".pyc")


def inside(path, folder):
    folder = folder.rstrip("/") + "/"
    return path == folder.rstrip("/") or path.startswith(folder)


def glob_match(path, pattern):
    pattern = pattern.rstrip("/")
    if fnmatch.fnmatchcase(path, pattern):
        return True
    if pattern.endswith("/**"):
        return inside(path, pattern[:-3])
    return inside(path, pattern) if not any(c in pattern for c in "*?[") else False


# ── a roadmap saját sora ─────────────────────────────────────────────────────
def own_cycle(text_cell, num):
    m = CYCLE_NUM_RE.search(text_cell or "")
    return bool(m) and int(m.group(1)) == num


def strip_own(text, num, rows, block):
    """A roadmap szövege a SAJÁT ciklus tartalma nélkül: a kivezetési táblában a
    saját létrehozójú sorok (`rows`), a saját `Cycle NN` fejléces bejegyzés
    (`block`), és az adatsor nélküli kivezetési szakasz (a váz első létrehozása). Az eredmény sor-lista, a sorvégi és
    az ismételt üres sorok nélkül — így két szöveg egyezése azt jelenti, hogy csak
    a saját ciklus tartalma változott."""
    titles = set()
    for lang in ("hu", "en"):
        try:
            titles.add(load_keys(lang)["sections"]["roadmap_removal_items"].strip().lower())
        except (SystemExit, KeyError, OSError, ValueError):
            pass
    try:
        titles.add(sec("roadmap_removal_items").strip().lower())
    except SystemExit:
        pass
    own_head = re.compile(r"^cycle[\s-]*0*" + str(num) + r"\b", re.IGNORECASE)

    lines = text.splitlines()
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        h = HEADING_RE.match(line)
        if block and h and own_head.match(h.group(2).strip()):
            level = len(h.group(1))
            i += 1
            while i < len(lines):
                h2 = HEADING_RE.match(lines[i])
                if h2 and len(h2.group(1)) <= level:
                    break
                i += 1
            continue
        if h and h.group(2).strip().lower() in titles:
            level = len(h.group(1))
            j = i + 1
            block = []
            while j < len(lines):
                h2 = HEADING_RE.match(lines[j])
                if h2 and len(h2.group(1)) <= level:
                    break
                block.append(lines[j])
                j += 1
            kept, data_rows, header_seen = [], 0, False
            for b in block:
                if TABLE_ROW_RE.match(b):
                    if TABLE_SEP_RE.match(b):
                        kept.append(b)
                        continue
                    if not header_seen:
                        header_seen = True
                        kept.append(b)
                        continue
                    cells = [c.strip() for c in b.strip().strip("|").split("|")]
                    if rows and len(cells) > 1 and own_cycle(cells[1], num):
                        continue
                    data_rows += 1
                kept.append(b)
            if data_rows:
                out.append(line)
                out.extend(kept)
            i = j
            continue
        out.append(line)
        i += 1
    norm, blank = [], False
    for line in out:
        line = line.rstrip()
        if not line:
            if blank:
                continue
            blank = True
        else:
            blank = False
        norm.append(line)
    while norm and not norm[-1]:
        norm.pop()
    while norm and not norm[0]:
        norm.pop(0)
    return norm


def roadmap_only_own(before, after, num, phase):
    """`02-spec` és `05-analyze` (a `02` fix-módja, a `spec-fixer` a `TMP4`/`TMP5`
    tételeknél): csak a saját kivezetési sor(ok); `quick-flow`: csak a saját
    `Cycle NN` bejegyzés."""
    rows, block = phase in ("02-spec", "05-analyze"), phase == "quick-flow"
    return strip_own(before, num, rows, block) == strip_own(after, num, rows, block)


def _input_titles():
    titles = {}
    for key in ("roadmap_input_from_prev", "roadmap_input_future"):
        names = set()
        for lang in ("hu", "en"):
            try:
                names.add(load_keys(lang)["sections"][key].strip().lower())
            except (SystemExit, KeyError, OSError, ValueError):
                pass
        try:
            names.add(sec(key).strip().lower())
        except SystemExit:
            pass
        titles[key] = names
    return titles


def strip_inputs(text):
    """(a roadmap a bemeneti szakaszok nélkül, {kulcs: a szakasz törzse}) — a kulcs
    az `Input from prev cycle` alszakasz befoglaló címsora, illetve a
    `Input for future cycles` szakasz neve."""
    titles = _input_titles()
    lines = (text or "").splitlines()
    rest, inputs, stack, i = [], {}, [], 0
    while i < len(lines):
        h = HEADING_RE.match(lines[i])
        if h:
            level, title = len(h.group(1)), h.group(2).strip()
            while stack and stack[-1][0] >= level:
                stack.pop()
            low = title.lower()
            kind = next((k for k, names in titles.items() if low in names), None)
            if kind:
                parent = stack[-1][1] if stack else ""
                key = (kind, parent if kind == "roadmap_input_from_prev" else "")
                j = i + 1
                while j < len(lines):
                    h2 = HEADING_RE.match(lines[j])
                    if h2 and len(h2.group(1)) <= level:
                        break
                    j += 1
                body = "\n".join(l.rstrip() for l in lines[i + 1:j]).strip("\n")
                inputs[key] = body
                i = j
                continue
            stack.append((level, title))
        rest.append(lines[i].rstrip())
        i += 1
    norm, blank = [], False
    for line in rest:
        if not line:
            if blank:
                continue
            blank = True
        else:
            blank = False
        norm.append(line)
    return "\n".join(norm).strip("\n"), inputs


CHECKBOX_RE = re.compile(r"^(\s*[-*]\s*)\[([ xX])\](.*)$")


def input_section_ok(old, new):
    """A bemeneti szakasz változása: hozzáfűzés, és a meglévő tételek lezárása
    (`[ ]` → `[x]`, a szöveg változatlan, mögötte megjegyzés) — más nem."""
    if new.startswith(old):
        return True
    o, n = old.splitlines(), new.splitlines()
    if len(n) < len(o):
        return False
    for a, b in zip(o, n):
        if a == b:
            continue
        ma, mb = CHECKBOX_RE.match(a), CHECKBOX_RE.match(b)
        if not (ma and mb and ma.group(2) == " " and mb.group(2) in "xX"
                and ma.group(1) == mb.group(1) and mb.group(3).startswith(ma.group(3).rstrip())):
            return False
    return True


UPCOMING_NAME = "spec-input-for-upcoming.md"
UPCOMING_RE = re.compile(r"^specs/(cycle-[^/]+)/" + re.escape(UPCOMING_NAME) + r"$")


def close_only(old, new):
    """(4) — csak meglévő tételek lezárása: a sorok száma és minden más sor
    változatlan; a változott sor `[ ]` → `[x]`, a szöveg változatlan, mögötte
    megjegyzés. Új tétel, szöveg-módosítás, törlés → nem."""
    o, n = old.splitlines(), new.splitlines()
    while n and not n[-1].strip() and len(n) > len(o):
        n.pop()
    if len(o) != len(n):
        return False
    return input_section_ok(old, "\n".join(n))


def roadmap_allowed(before, after, num, phase):
    """A roadmap-változás megengedett-e: a bemeneti szakaszokba csak hozzáfűzés, a
    többi rész változatlan — vagy (a `ROADMAP_PHASES` fázisaiban) csak a saját sor."""
    b_rest, b_in = strip_inputs(before)
    a_rest, a_in = strip_inputs(after)
    for key, old in b_in.items():
        new = a_in.get(key)
        if new is None or not input_section_ok(old, new):
            return False
    if b_rest == a_rest:
        return True
    if phase in ROADMAP_PHASES:
        return roadmap_only_own(b_rest, a_rest, num, phase)
    return False


# ── tervezési mód ────────────────────────────────────────────────────────────
def find_base(own, cycle_rel, num, quick, since_tag, root):
    """Az előző fázis-záró commit a saját commitok között (újabbtól régebbiig)."""
    if quick and not since_tag:
        out = git(["log", "--no-merges", "--format=%H", own["range"], "--", cycle_rel], root) or ""
        shas = [s for s in out.split() if s]
        return shas[0] if shas else None
    if since_tag:
        rx = re.compile(r"^cycle-0*" + str(num) + r":\s*" + re.escape(since_tag) + r"\s*$")
    else:
        rx = re.compile(r"^cycle-0*" + str(num) + r":\s")
    for sha, subject in own["commits"]:
        if rx.match(subject):
            return sha
    return None


def planning(args, root, cycle_rel, num):
    main_ref = resolve_main(args.main, args.conventions, root)
    if not main_ref:
        print("HIBA: a fő branch nem oldható fel (`--main`, a conventions.md "
              f"`{fld('f_main_branch')}` mezője, `main`/`master`).", file=sys.stderr)
        return 2
    rng = f"{main_ref}..HEAD"
    out = git(["log", "--no-merges", "--format=%H%x09%s", rng], root)
    if out is None:
        print(f"HIBA: a `git log {rng}` nem futott le.", file=sys.stderr)
        return 2
    commits = [tuple(l.split("\t", 1)) if "\t" in l else (l, "") for l in out.splitlines() if l]
    own = {"range": rng, "commits": commits}
    quick = "_quick-flow_" in Path(cycle_rel).name
    base = find_base(own, cycle_rel, num, quick, args.since_tag, root)

    phase_commits = []
    for sha, subject in commits:
        if sha == base:
            break
        phase_commits.append((sha, subject))

    base_ref = base or (git(["merge-base", main_ref, "HEAD"], root) or "").strip() or None
    keep = set(args.keep or [])
    found = []   # (útvonal, forrás)

    def restored(path):
        """A fájl mai állapota azonos az alapéval (visszaállítva, vagy nem is
        változott nettó módon) — nem számít változásnak."""
        if not base_ref:
            return False
        at_base = git(["rev-parse", "--verify", "--quiet", f"{base_ref}:{path}"], root)
        wt = Path(root) / path
        if at_base is None:
            return not wt.exists()
        if not wt.is_file():
            return False
        now = git(["hash-object", "--", path], root)
        return now is not None and now.strip() == at_base.strip()

    def judge(path, source, before, after):
        if inside(path, cycle_rel) or path in keep or noise(path) or restored(path):
            return
        if path == ROADMAP and roadmap_allowed(before(), after(), num, args.phase):
            return
        if UPCOMING_RE.match(path) and close_only(before() or "", after() or ""):
            return
        found.append((path, source))

    for sha, subject in phase_commits:
        short = sha[:7]
        for path in commit_files(sha, root):
            judge(path, f"commit {short} „{subject}”",
                  lambda p=path, s=sha: file_at(f"{s}^", p, root) if ref_exists(f"{s}^", root) else "",
                  lambda p=path, s=sha: file_at(s, p, root))
    changes = worktree_changes(root)
    if changes is None:
        print("HIBA: a `git status` nem futott le.", file=sys.stderr)
        return 2
    for path, code in changes:
        judge(path, f"munkafa ({code})",
              lambda p=path: file_at("HEAD", p, root),
              lambda p=path: worktree_text(p, root))

    if base:
        print(f"Alap: {base} (az előző fázis-záró commit: „{dict(commits).get(base, '')}”)")
    else:
        print(f"Alap: {base_ref or '?'} (nincs előző fázis-záró commit — a fő branch "
              "elágazási pontja, a teljes saját tartomány számít)")
    print(f"Fő branch: {main_ref} · vizsgált saját commitok: {len(phase_commits)}")
    return report(found, cycle_rel)


# ── validálási mód ───────────────────────────────────────────────────────────
def dirty_map(root):
    changes = worktree_changes(root)
    if changes is None:
        return None
    return {p: content_hash(p, root) for p, _ in changes}


def snapshot(args, root, cycle_rel):
    head = (git(["rev-parse", "HEAD"], root) or "").strip()
    dm = dirty_map(root)
    if not head or dm is None:
        print("HIBA: a HEAD vagy a `git status` nem olvasható.", file=sys.stderr)
        return 2
    # A javítás előtti munkafa (a hurok köztes, commitolatlan javításaival) egy
    # commit-objektumban — a munkafát és az indexet nem érinti. Ebből építhető fel a
    # javítás előtti állapot egy ideiglenes worktree-ben, ha egy bukást „örököltnek”
    # kell bizonyítani (a követetlen új fájlokat nem tartalmazza).
    stash = (git(["stash", "create"], root, check_rc=False) or "").strip() or None
    data = {"cycle": cycle_rel, "head": head, "stash": stash, "dirty": dm}
    p = Path(args.snapshot)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Pillanatkép: {p} (HEAD {head[:7]}, {len(dm)} változott fájl a munkafában)")
    return 0


def compare(args, root, cycle_rel):
    try:
        snap = json.loads(Path(args.compare).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        print(f"HIBA: a pillanatkép nem olvasható: {args.compare}", file=sys.stderr)
        return 2
    # a pillanatkép fájlja maga nem változás
    try:
        snap_rel = str(Path(args.compare).resolve().relative_to(Path(root).resolve()))
    except ValueError:
        snap_rel = None
    changed = {}
    head = (git(["rev-parse", "HEAD"], root) or "").strip()
    if head and head != snap["head"]:
        out = git(["log", "--no-merges", "--format=%H%x09%s", f"{snap['head']}..HEAD"], root) or ""
        for line in out.splitlines():
            sha, _, subject = line.partition("\t")
            for path in commit_files(sha, root):
                changed.setdefault(path, f"commit {sha[:7]} „{subject}”")
    now = dirty_map(root) or {}
    before = snap.get("dirty", {})
    for path in set(now) | set(before):
        if path in changed:
            continue
        if now.get(path, "∅") != before.get(path, "∅"):
            changed[path] = "munkafa"
    # A tervezési dokumentumok és a drift-fájlok írhatók: a mechanikus javítás és a
    # jóváhagyott drift beépítése — a tartalmi határt a `contract-guard.py` őrzi.
    planning_docs = {f"{cycle_rel}/{n}" for n in ("spec.md", "plan.md", "tasks.md", "spec-plan.md")}
    drift_re = re.compile(r"^" + re.escape(cycle_rel) + r"/(?:spec|plan)-drift-\d{2}\.md$")
    deny = VALIDATE_DENY + list(args.deny or [])
    allow = list(args.allow or [])
    keep = set(args.keep or [])
    cycle_name = Path(cycle_rel).name
    round_rel = None
    if args.round_dir:
        rd = Path(args.round_dir)
        rd_abs = rd if rd.is_absolute() else (Path(root) / rd)
        if not rd_abs.exists() and (Path.cwd() / rd).exists():
            rd_abs = Path.cwd() / rd
        try:
            round_rel = rd_abs.resolve().relative_to(Path(root).resolve()).as_posix()
        except ValueError:
            print(f"HIBA: a kör mappája nincs a git munkafán belül: {args.round_dir}",
                  file=sys.stderr)
            return 2
        if not inside(round_rel, cycle_rel):
            print(f"HIBA: a kör mappája nem a ciklus mappájában van: {args.round_dir}",
                  file=sys.stderr)
            return 2
    found = []
    for path, source in sorted(changed.items()):
        if path in keep or path == snap_rel or noise(path):
            continue
        m = re.match(r"^specs/(cycle-[^/]+)/", path)
        if path == ROADMAP:
            before = file_at(snap["head"], path, root) if snap.get("head") else ""
            if not roadmap_allowed(before, worktree_text(path, root), -1, None):
                found.append((path, source + " — a roadmapban csak a bemeneti szakaszokba "
                              "fűzhetsz hozzá"))
            continue
        um = UPCOMING_RE.match(path)
        if um:
            before = file_at(snap["head"], path, root) if snap.get("head") else ""
            after = worktree_text(path, root)
            own_ok = um.group(1) == cycle_name and input_section_ok(before or "", after or "")
            if not (own_ok or close_only(before or "", after or "")):
                found.append((path, source + (" — a saját `" + UPCOMING_NAME + "`-be csak hozzáfűzés"
                              if um.group(1) == cycle_name else
                              " — más ciklus `" + UPCOMING_NAME + "`-jében csak egy tétel lezárása")))
            continue
        if path in planning_docs or drift_re.match(path):
            if any(glob_match(path, d) for d in (args.deny or [])):
                found.append((path, source + " — tiltott"))
            continue
        if m and m.group(1) != cycle_name:
            found.append((path, source + " — más ciklus mappája"))
        elif any(glob_match(path, d) for d in deny):
            found.append((path, source + " — tiltott"))
        elif round_rel and inside(path, cycle_rel) and not inside(path, round_rel):
            found.append((path, source + " — a ciklus mappája, a saját kör mappáján kívül"))
        elif allow and not any(glob_match(path, a) for a in allow):
            found.append((path, source + " — a megengedett halmazon kívül"))
    print(f"Pillanatkép: HEAD {snap['head'][:7]} → {head[:7] if head else '?'} · "
          f"változott útvonal: {len(changed)}")
    if args.json:
        # gépi kimenet a kör „Javított tételek” táblájához (`round-log.py fix --scope-json`):
        # a javítás által ténylegesen érintett fájlok — a zaj és a pillanatkép nélkül
        listed = sorted(p for p in changed if not (p in keep or p == snap_rel or noise(p)))
        data = {"verdict": "OUTSIDE" if found else "CLEAN", "changed": listed,
                "outside": sorted({p for p, _ in found})}
        out = Path(args.json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report(found, cycle_rel)


def report(found, cycle_rel):
    if not found:
        print("VERDICT: CLEAN")
        return 0
    print("VERDICT: OUTSIDE")
    print(f"A hatókörön kívüli változások ({len(found)}; a ciklus mappája: {cycle_rel}/):")
    seen = set()
    for path, source in found:
        if (path, source) in seen:
            continue
        seen.add((path, source))
        print(f"  - {path}  [{source}]")
    return 1


DOC_SYNC_OWNED = ["docs-generated/**", "specs/test-conventions.md"]


def protected(args, root):
    """`--protected-since`: a `08` kizárólagos fájljai (a generált dokumentáció és a teszt-
    elvárás regiszter) más fázisban nem írhatók — az implementálás a záró commitja előtt ezzel
    nézi meg, nem írt-e beléjük. Csak a NEVEKET listázza, semmit nem állít vissza."""
    base = args.protected_since
    if not ref_exists(base, root):
        print(f"HIBA: a viszonyítási pont nem oldható fel: {base}", file=sys.stderr)
        return 2
    changed = set()
    out = git(["diff", "--name-only", base, "--"], root) or ""
    changed.update(l.strip() for l in out.splitlines() if l.strip())
    untracked = git(["ls-files", "--others", "--exclude-standard"], root) or ""
    changed.update(l.strip() for l in untracked.splitlines() if l.strip())
    patterns = DOC_SYNC_OWNED + list(args.deny or [])
    keep = set(args.keep or [])
    hits = sorted(p for p in changed if p not in keep and any(glob_match(p, g) for g in patterns))
    if not hits:
        print(f"VERDICT: CLEAN — a `08` fájljaihoz nem nyúlt semmi ({base} óta)")
        return 0
    print("VERDICT: OUTSIDE — a `08` kizárólagos fájljai változtak (a generált dokumentáció és a "
          "teszt-elvárás regiszter a `08`-é; a visszatérő teszt-elvárás a `08`-nak szóló "
          "`*-input-from-prev.md` tétel, az új tesztfájl egy `check-log.md` sor):")
    for h in hits:
        print(f"  - {h}")
    return 1


def main():
    ap = argparse.ArgumentParser(description="Írás-hatókör kapu (tervezési és validálási mód).")
    ap.add_argument("cycle", help="a ciklus mappája (pl. specs/cycle-03-orders)")
    ap.add_argument("--phase", help="tervezési mód: a fázis tagje (02-spec, 03a-code-plan, "
                    "03b-test-plan, 04-tasks, 05-analyze, quick-flow)")
    ap.add_argument("--since-tag", help="tervezési mód: csak ezzel a taggel záró commit "
                    "számít előző fázis-záró commitnak (pl. 02-spec)")
    ap.add_argument("--main", help="a fő branch neve vagy ref-je (alap: a conventions.md "
                    "mezője, origin/main, main, origin/master, master)")
    ap.add_argument("--conventions", default="conventions.md")
    ap.add_argument("--snapshot", help="validálási mód: pillanatkép írása ebbe a fájlba")
    ap.add_argument("--compare", help="validálási mód: összevetés ezzel a pillanatképpel")
    ap.add_argument("--allow", action="append", help="validálási mód: megengedett glob")
    ap.add_argument("--deny", action="append", help="validálási mód: további tiltott glob")
    ap.add_argument("--round-dir", help="validálási mód: a javító kör saját kör-mappája — a "
                    "ciklus mappájában csak ez írható")
    ap.add_argument("--keep", action="append", help="a felhasználó saját fájlja — nem sértés")
    ap.add_argument("--protected-since", metavar="REF",
                    help="a `08` fájljainak határa (az implementálás minden ágán, a záró commit "
                         "előtt): a REF óta (commitok + munkafa) érintett `docs-generated/**` és "
                         "`specs/test-conventions.md` fájlok — és a `--deny` mintái; exit 1, ha van")
    ap.add_argument("--json", help="validálási mód, `--compare` mellett: gépi kimenet ebbe a "
                    "fájlba (`verdict`, a javítás által érintett `changed` fájlok, `outside`) — a "
                    "`round-log.py fix --scope-json` olvassa")
    args = ap.parse_args()

    cycle_abs = Path(args.cycle).resolve()
    if not cycle_abs.is_dir():
        print(f"HIBA: nem létező ciklusmappa: {args.cycle}", file=sys.stderr)
        return 2
    root = (git(["rev-parse", "--show-toplevel"], str(cycle_abs)) or "").strip()
    if not root:
        print("HIBA: nem git munkafa (No-VCS ágon ez a kapu kimarad).", file=sys.stderr)
        return 2
    if not Path(args.conventions).is_file() and (Path(root) / args.conventions).is_file():
        args.conventions = str(Path(root) / args.conventions)
    try:
        cycle_rel = cycle_abs.relative_to(Path(root).resolve()).as_posix()
    except ValueError:
        print(f"HIBA: a ciklusmappa nincs a git munkafán belül: {args.cycle}", file=sys.stderr)
        return 2
    m = CYCLE_NUM_RE.search(cycle_abs.name)
    if not m:
        print(f"HIBA: a mappanévből nem olvasható ki a ciklusszám: {cycle_abs.name}", file=sys.stderr)
        return 2
    num = int(m.group(1))
    if args.keep:
        args.keep = [re.sub(r"^\./", "", k.replace("\\", "/")) for k in args.keep]

    if args.protected_since:
        return protected(args, root)
    modes = [bool(args.phase), bool(args.snapshot), bool(args.compare)]
    if sum(modes) != 1:
        print("HIBA: pontosan egy kell: `--phase` (tervezési mód) vagy `--snapshot` / "
              "`--compare` (validálási mód).", file=sys.stderr)
        return 2
    if args.phase:
        return planning(args, root, cycle_rel, num)
    if args.snapshot:
        return snapshot(args, root, cycle_rel)
    return compare(args, root, cycle_rel)


if __name__ == "__main__":
    sys.exit(main())
