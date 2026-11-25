#!/usr/bin/env python3
"""A keret saját fájljai a célprojektben, és a ciklus kódjának ujjlenyomata — közös modul.

Miért kell: a ciklus diffjében a keret telepítőjének (vagy a `00`-nak) a fájljai is
megjelennek — egy újratelepítés commitja, egy `conventions.md`-sor. Ezek nem a ciklus
munkái: a kódreview ne vegye őket terven kívüli változásnak, és a validálás óta mért
„kódváltozás” se számolja őket. A lista fájlokból jön, ezért nem a modell állítja össze,
hanem ez a modul; a `review-diff.py`, a `pr-round.py`, a `run-tests.py` és a `phase-commit.py`
importálja.

A keret fájljai:
  · a projekt MINDEN `<platform-mappa>/alespec-install.json`-jának `files` listája — a
    munkafa és a megadott revíziók (`HEAD`, a fő ág, a kör commitja) nyilvántartásainak
    uniója, így az újratelepítéskor törölt vagy átnevezett keretfájl is kimarad;
  · maguk az `alespec-install.json` fájlok;
  · a `conventions.md`;
  · minden `.alespec-*/` mappa, a `.alespec-hooks/` és a `.alespec-plugins/` kivételével (a
    hookot és a projekt saját pluginjait a projekt írja — az a projekt kódja).
Olvashatatlan nyilvántartás → figyelmeztetés (`warnings`), a többi fájl ettől még kimarad.

A kód ujjlenyomata (`worktree_fingerprint`, `rev_fingerprint`): a fájlok útvonala és a
tartalmuk blob-azonosítója, rendezve, `sha256`-tal összegezve. A munkafánál a követett
fájlok és a nem gitignore-olt új fájlok a munkafa szerinti tartalommal (a munkafából
törölt követett fájl kimarad) — egy ideiglenes indexben (`git add -A`), a valódi index
érintetlen (a másolata a módosítási idővel együtt készül — különben egy, az index írásával
azonos másodpercben módosított, azonos méretű fájl régi tartalma kerülne a fába). Kimarad: a
`specs/`, a `docs-generated/`, a `test-runs/`, a `README*`, a `.gitignore` fájlok és a keret
fájljai. Két ujjlenyomat egyezése = a két állapotban a ciklus kódja azonos.

A validált kód a git által vihető kód: a kör fáját és a commitolandó (vagy commitolt) fát
összevetve (`tree_fingerprint`, `tree_entries`) kimarad minden út, amely egyik alap-fában
(`bases`: a kör commitja és a másik oldal fája) sincs meg, és a mai ignore-szabályok szerint
ignorált — így egy tesztfutás nem követett termékére egy `.gitignore`-sor elég, újravalidálás
nélkül; egy követett, később törölt és gitignore-olt fájl viszont nem rejtőzik el.

Modulként: `FrameworkFiles`, `exclude_pathspecs()`, `worktree_fingerprint()`,
`rev_fingerprint()`, `fingerprint_diff()`, `tree_entries()`, `tree_fingerprint()`, `tree_diff()`,
`untracked_code()`, `tree_paths()`, `has_tree()`.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

# A platformok mappái (az `install-helper.py` `SCRIPTS_DIR_BY_PLATFORM` szülőmappái — az
# `install-helper.py` nem települ a célprojektbe, ezért nem importálható; a T0 méri az egyezést).
PLATFORM_DIRS = (".claude", ".cursor", ".codex", ".agents", ".github")
INSTALL_FILE = "alespec-install.json"
CONVENTIONS = "conventions.md"
ALESPEC_PREFIX = ".alespec-"
# A `.alespec-*` mappák közül ezek a projekt kódja (a hooknak a telepítő csak a vázát adja,
# a projekt saját pluginjait kézzel másolja be) — review-zott, a ciklus kódjába és az
# ujjlenyomatba számít.
PROJECT_OWNED = (".alespec-hooks", ".alespec-plugins")
# Az ujjlenyomatból kimaradó, nem keret-fájlok: a tervezési dokumentumok (a kör saját
# artefaktumaival), a generált dokumentáció, a cikluson kívüli tesztfuttatások fája
# (`test-runs/` — sosem ciklus-bizonyíték) és a `08-doc-sync` README-i.
CODE_EXCLUDED_DIRS = ("specs/", "docs-generated/", "test-runs/")
README_RE = re.compile(r"(^|/)readme[^/]*$", re.IGNORECASE)
# A `.gitignore` nem kód: egy tesztfutás termékének kizárása ne változtassa meg a validált kódot.
GITIGNORE_RE = re.compile(r"(^|/)\.gitignore$")
# A tárolt `code_fingerprint` képletének változata (a `run-tests.py` írja a `results.json`-ba).
FINGERPRINT_VERSION = 2


def _git(root, *args, env=None):
    try:
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                              encoding="utf-8", errors="replace", env=env, timeout=300)
    except (OSError, subprocess.SubprocessError):
        return None


def _registry_files(text):
    """Egy `alespec-install.json` szövegéből a `files` kulcsai, vagy None (olvashatatlan)."""
    try:
        data = json.loads(text)
    except ValueError:
        return None
    files = data.get("files") if isinstance(data, dict) else None
    if not isinstance(files, dict):
        return None
    out = set()
    for key in files:
        key = str(key).replace("\\", "/")
        out.add(key[2:] if key.startswith("./") else key)
    return out


class FrameworkFiles:
    """A keret fájljai egy projektben. `revs`: azok a revíziók, amelyek nyilvántartása is számít."""

    def __init__(self, root=".", revs=("HEAD",)):
        self.root = Path(root)
        self.files = {CONVENTIONS}
        self.dirs = set()
        self.warnings = []
        for pdir in PLATFORM_DIRS:
            rel = f"{pdir}/{INSTALL_FILE}"
            self.files.add(rel)
            path = self.root / rel
            if path.is_file():
                try:
                    found = _registry_files(path.read_text(encoding="utf-8"))
                except OSError:
                    found = None
                if found is None:
                    self.warnings.append(rel)
                else:
                    self.files |= found
            for rev in revs or ():
                r = _git(self.root, "show", f"{rev}:{rel}")
                if r is None or r.returncode != 0:
                    continue
                found = _registry_files(r.stdout)
                if found is None:
                    self.warnings.append(f"{rev}:{rel}")
                else:
                    self.files |= found
        names = set()
        try:
            names |= {p.name for p in self.root.iterdir() if p.is_dir()}
        except OSError:
            pass
        for rev in revs or ():
            r = _git(self.root, "ls-tree", "--name-only", rev)
            if r is not None and r.returncode == 0:
                names |= set(r.stdout.splitlines())
        self.dirs = {n for n in names if n.startswith(ALESPEC_PREFIX) and n not in PROJECT_OWNED}

    def excluded(self, path):
        """A keret fájlja-e az útvonal (a projekt gyökeréhez képest, `/`-rel)."""
        path = path.replace("\\", "/")
        if path in self.files:
            return True
        top = path.split("/", 1)[0]
        return "/" in path and top in self.dirs

    def pathspecs(self):
        """A kizárás `git` pathspec-alakban (`:(exclude,literal)<út>`)."""
        out = [f":(exclude,literal){d}/" for d in sorted(self.dirs)]
        out += [f":(exclude,literal){f}" for f in sorted(self.files)]
        return out


def exclude_pathspecs(root=".", revs=("HEAD",)):
    return FrameworkFiles(root, revs).pathspecs()


def code_excluded(path, frame):
    """Kimarad-e az útvonal a ciklus kódjából (ujjlenyomat, kódváltozás-mérés)."""
    path = path.replace("\\", "/")
    return (path.startswith(CODE_EXCLUDED_DIRS) or bool(README_RE.search(path))
            or bool(GITIGNORE_RE.search(path)) or frame.excluded(path))


def _digest(entries):
    h = hashlib.sha256()
    for path, blob in sorted(entries):
        h.update(f"{path}\0{blob}\n".encode("utf-8"))
    return h.hexdigest()


def _ls_tree(root, tree):
    """{út: objektum-azonosító} egy fa összes fájljára, vagy None."""
    r = _git(root, "ls-tree", "-r", "-z", "--full-tree", tree)
    if r is None or r.returncode != 0:
        return None
    out = {}
    for item in r.stdout.split("\0"):
        if not item or "\t" not in item:
            continue
        meta, path = item.split("\t", 1)
        parts = meta.split()
        if len(parts) >= 3:
            out[path] = parts[2]
    return out


def _ignored(root, path):
    """A `.gitignore` kizárja-e az utat (`git check-ignore`)."""
    r = _git(root, "check-ignore", "-q", "--", path.rstrip("/"))
    return r is not None and r.returncode == 0


def worktree_tree(root=".", skip=CODE_EXCLUDED_DIRS):
    """A munkafa fája egy ideiglenes indexből: a követett fájlok és a nem gitignore-olt új
    fájlok a munkafa szerinti tartalommal, a törölt követett fájl nélkül. → fa-azonosító vagy None.
    A valódi index érintetlen (a másolata az ideiglenes index alapja — a stat-gyorsítótár miatt).
    A `skip` mappáit nem olvassa újra (a kör saját, sokszor nagy artefaktumai a `specs/` alatt):
    ott a fa a valódi index szerinti állapotot hordozza — a kódból úgyis kimaradnak."""
    r = _git(root, "rev-parse", "--git-path", "index")
    if r is None or r.returncode != 0:
        return None
    real_index = Path(r.stdout.strip())
    if not real_index.is_absolute():
        real_index = Path(root) / real_index
    tmpdir = tempfile.mkdtemp(prefix="alespec-index-")
    try:
        tmp_index = Path(tmpdir) / "index"
        env = dict(os.environ, GIT_INDEX_FILE=str(tmp_index))
        if real_index.is_file():
            shutil.copy2(real_index, tmp_index)
        else:
            head = _git(root, "rev-parse", "--verify", "-q", "HEAD^{tree}")
            if head is not None and head.returncode == 0:
                _git(root, "read-tree", "HEAD", env=env)
        # Egy gitignore-olt mappa kizárása a `git add`-ot hibával (`exit 1`, „paths are ignored”)
        # állítaná meg — a fa és vele az ujjlenyomat csendben elmaradna (pl. a `test-runs/`).
        # Az ignorált mappát a `git add -A` amúgy sem veszi fel: kizárni csak a többit kell.
        excluded = [d for d in skip if not _ignored(root, d)]
        add = _git(root, "add", "-A", "--", ".", *[f":(exclude){d}" for d in excluded], env=env)
        if add is None or add.returncode != 0:
            return None
        tree = _git(root, "write-tree", env=env)
        if tree is None or tree.returncode != 0:
            return None
        return tree.stdout.strip() or None
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def _fingerprint(root, tree, frame):
    entries = _ls_tree(root, tree)
    if entries is None:
        return None
    return _digest((p, b) for p, b in entries.items() if not code_excluded(p, frame))


def worktree_fingerprint(root=".", revs=("HEAD",)):
    """(ujjlenyomat, fa-azonosító) a munkafa mostani tartalmára, vagy (None, None)."""
    frame = FrameworkFiles(root, revs)
    tree = worktree_tree(root)
    if not tree:
        return None, None
    return _fingerprint(root, tree, frame), tree


def rev_fingerprint(rev, root=".", revs=("HEAD",)):
    """Egy commit (vagy fa) ujjlenyomata, ugyanazzal a kizárással, vagy None."""
    frame = FrameworkFiles(root, tuple(revs) + (rev,))
    return _fingerprint(root, rev, frame)


def fingerprint_diff(old_tree, new_tree, root=".", revs=("HEAD",)):
    """A két fa között eltérő, a kódhoz tartozó fájlok (rendezve), vagy None (egy fa nincs meg —
    például egy másik gépen készült kör ideiglenes fája)."""
    frame = FrameworkFiles(root, tuple(revs))
    a, b = _ls_tree(root, old_tree), _ls_tree(root, new_tree)
    if a is None or b is None:
        return None
    paths = {p for p in set(a) | set(b) if a.get(p) != b.get(p)}
    return sorted(p for p in paths if not code_excluded(p, frame))


def tree_paths(tree, root="."):
    """Egy fa (vagy commit) összes fájljának útja (halmaz), vagy None."""
    entries = _ls_tree(root, tree) if tree else None
    return None if entries is None else set(entries)


def has_tree(tree, root="."):
    """Megvan-e a fa (vagy commit) ebben a tárolóban."""
    if not tree:
        return False
    r = _git(root, "cat-file", "-e", f"{tree}^{{tree}}")
    return r is not None and r.returncode == 0


def ignored_paths(paths, root="."):
    """Az útvonalak közül azok, amelyeket a mai ignore-szabályok kizárnak — a git indexétől
    függetlenül (`git check-ignore --no-index --stdin`, egy hívás). → halmaz, vagy None (hiba)."""
    paths = list(paths)
    if not paths:
        return set()
    try:
        r = subprocess.run(["git", "-C", str(root), "check-ignore", "--no-index", "--stdin", "-z"],
                           input="\0".join(paths) + "\0", capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=300)
    except (OSError, subprocess.SubprocessError):
        return None
    if r.returncode not in (0, 1):
        return None
    return {p for p in r.stdout.split("\0") if p}


def tree_entries(tree, root=".", revs=("HEAD",), bases=("HEAD",)):
    """{út: blob} egy fa kódjára: a kódkizárás után kimarad minden út, amely egyik `bases`
    fában sincs meg, és a mai ignore-szabályok szerint ignorált. → szótár, vagy None."""
    entries = _ls_tree(root, tree)
    if entries is None:
        return None
    frame = FrameworkFiles(root, tuple(revs))
    code = {p: b for p, b in entries.items() if not code_excluded(p, frame)}
    known = set()
    for base in bases or ():
        found = _ls_tree(root, base) if base else None
        if found is not None:
            known |= set(found)
    ignored = ignored_paths(sorted(p for p in code if p not in known), root)
    if ignored is None:
        return None
    return {p: b for p, b in code.items() if p not in ignored}


def tree_fingerprint(tree, root=".", revs=("HEAD",), bases=("HEAD",)):
    """Egy fa ujjlenyomata a `tree_entries` szabályával, vagy None."""
    entries = tree_entries(tree, root, revs, bases)
    return None if entries is None else _digest(entries.items())


def tree_diff(old_tree, new_tree, root=".", revs=("HEAD",), bases=("HEAD",)):
    """A két fa között eltérő kódfájlok a `tree_entries` szabályával (rendezve), vagy None."""
    a = tree_entries(old_tree, root, revs, bases)
    b = tree_entries(new_tree, root, revs, bases)
    if a is None or b is None:
        return None
    return sorted(p for p in set(a) | set(b) if a.get(p) != b.get(p))


def untracked_code(tree, root=".", revs=("HEAD",)):
    """A fa kódfájljai közül azok, amelyeket a git nem követ (az index nem ismeri), rendezve."""
    entries = _ls_tree(root, tree)
    r = _git(root, "ls-files", "-z")
    if entries is None or r is None or r.returncode != 0:
        return []
    frame = FrameworkFiles(root, tuple(revs))
    tracked = set(r.stdout.split("\0"))
    return sorted(p for p in entries if p not in tracked and not code_excluded(p, frame))


def untracked(paths, root="."):
    """Az útvonalak közül azok, amelyeket a git nem követ (a `.gitignore` javaslatához)."""
    env = dict(os.environ, GIT_LITERAL_PATHSPECS="1")
    r = _git(root, "ls-files", "-z", "--", *paths, env=env) if paths else None
    tracked = set((r.stdout if r is not None and r.returncode == 0 else "").split("\0"))
    return [p for p in paths if p not in tracked]
