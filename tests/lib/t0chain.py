"""T0/scripts/fingerprint-chain — a validált és a commitolt kód láncának garanciái, token nélkül.

A ciklusvég ujjlenyomat-hibája háromszor jött elő, mindig egy olyan kombinációból, amelyre nem
volt teszt. Ezért itt nem esetek, hanem invariánsok szólnak, amelyeket minden forgatókönyv és
minden véletlen műveletsor végén mérünk, egy eldobható tárolóban, a valódi scriptekkel
(`run-tests.py` egy apró `unittest`-táblával, `phase-commit.py` `07` / `08` /
`validate-quick-flow`, `pr-round.py fresh` / `skip`, `validate-gate-check.py --stage start`):

  G1 — nincs késői megállás: ha a `07` záró commitja `exit 0`-val lezárt (a legutóbbi körre),
       és utána a ciklus ágán csak nem-kód (a `08` fájljai, a keret fájljai, a `.gitignore`, a
       `specs/`) változott, a `fresh` és a `skip` nem áll meg (a fő ág behozatlan csúcsa
       kivétel);
  G2 — nincs hamis zöld: ha a `fresh` / `skip` `exit 0`, a `HEAD` kódja pontosan az, amin a kör
       tesztjei futottak — a kör indításakor a git megkerülésével készült pillanatkép (`os.walk`
       + `sha256` a nyers bájtokon), a végső ignore-szabályok szerint ignorált, a kör commitjában
       és a `HEAD`-ben sem lévő utak nélkül; a `HEAD` oldala a kicsekkolt alak
       (`git cat-file --filters`);
  G3 — a teendő elég: minden megállás teendőjét gépileg végrehajtva (`--add`, `.gitignore`-sor +
       `--add .gitignore`, törlés) a lánc újravalidálás nélkül zöld, ha a kód nem változott; ha
       változott, az új kör után zöld.

A mérce (a G2 pillanatképe és a kódkizárás) a `framework_files`-tól független megvalósítás.

Visszajátszás: `python3 -m tests.lib.t0chain --seed <n>` (egy véletlen sorozat), `--case <név>`
(egy forgatókönyv), `--old <rev>` (a scriptek egy régi revízióból, `git archive`).
"""

import hashlib
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .cases import Result
from .config import ROOT

GIT_ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@t"}
CI_ENV_KEYS = ("AS_CI_RUN", "CI", "GITHUB_ACTIONS", "TF_BUILD", "GITLAB_CI", "JENKINS_URL",
               "BUILDKITE", "CIRCLECI", "AS_SONAR_SCOPE", "AS_ENV_FROM_FILES")
CYCLE = "specs/cycle-01-x"
PLATFORM_DIRS = (".claude", ".cursor", ".codex", ".agents", ".github")
SEEDS = 100
SEED_CHUNK = 10
ALLOWED_FINISH = 8

TEST_FILE = """import os
import pathlib
import unittest


class T(unittest.TestCase):
    def test_a(self):
        target = os.environ.get("CHAIN_WRITE")
        if target:
            p = pathlib.Path(target)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("run\\n")
        self.assertTrue(True)
"""
ROW = ("| unit | gyors | — | `python3 -m unittest discover -s tests` | — | — | — | lokális | validate |\n")
SPEC = "# Spec\n\n**Státusz:** Kész\n\n- [x] DoD-01 — kész\n"
TASKS = "# Taskok\n\n**Státusz:** Kész\n\n- [x] T001 kész\n"


class Violation(Exception):
    pass


# ── a független mérce ────────────────────────────────────────────────────────

def _sha(data):
    return hashlib.sha256(data).hexdigest()


def snapshot(root):
    """{út: sha256} a munkafa minden fájljára (a `.git` nélkül), a git megkerülésével."""
    out = {}
    for dirpath, dirnames, filenames in os.walk(root):
        if Path(dirpath) == root and ".git" in dirnames:
            dirnames.remove(".git")
        for name in filenames:
            path = Path(dirpath) / name
            if path.is_symlink():
                continue
            out[path.relative_to(root).as_posix()] = _sha(path.read_bytes())
    return out


class Frame:
    """A keret fájljai — a `framework_files`-tól független olvasat (a nyilvántartások uniója)."""

    def __init__(self, root, revs):
        self.files = {"conventions.md"} | {f"{d}/alespec-install.json" for d in PLATFORM_DIRS}
        for d in PLATFORM_DIRS:
            texts = []
            p = root / d / "alespec-install.json"
            if p.is_file():
                texts.append(p.read_text(encoding="utf-8"))
            for rev in revs:
                r = _git(root, "show", f"{rev}:{d}/alespec-install.json")
                if r.returncode == 0:
                    texts.append(r.stdout)
            for t in texts:
                try:
                    self.files |= {k[2:] if k.startswith("./") else k for k in json.loads(t).get("files", {})}
                except (ValueError, AttributeError):
                    pass

    def not_code(self, path):
        base = path.rsplit("/", 1)[-1]
        top = path.split("/", 1)[0]
        return (path.startswith(("specs/", "docs-generated/", "test-runs/")) or base.lower().startswith("readme")
                or base == ".gitignore" or path in self.files
                or ("/" in path and top.startswith(".alespec-") and top != ".alespec-hooks"))


def _git(root, *args, input=None):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=dict(os.environ, **GIT_ENV), input=input)


def _tree_paths(root, rev):
    r = _git(root, "ls-tree", "-r", "-z", "--name-only", rev)
    return set(p for p in r.stdout.split("\0") if p) if r.returncode == 0 else set()


def _ignored(root, paths):
    if not paths:
        return set()
    r = _git(root, "check-ignore", "--no-index", "--stdin", "-z", input="\0".join(paths) + "\0")
    return set(p for p in r.stdout.split("\0") if p)


def head_code(root, frame):
    out = {}
    for p in _tree_paths(root, "HEAD"):
        if frame.not_code(p):
            continue
        r = subprocess.run(["git", "cat-file", "--filters", f"HEAD:{p}"], cwd=root, capture_output=True)
        out[p] = _sha(r.stdout)
    return out


# ── a lánc ───────────────────────────────────────────────────────────────────

def keret(base, src_scripts, src_lang):
    """A scriptek másolata: a validálás záró kapuja zöld csonk (a lánc a kód-összevetést méri, a kör
    bizonyítékait a `phase-commit/close-gate` méri); a valódi kapu `vgc_real.py` néven."""
    tools = base / "scripts"
    if not tools.is_dir():
        shutil.copytree(src_scripts, tools, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(src_lang, base / "lang")
        shutil.copy2(tools / "validate-gate-check.py", tools / "vgc_real.py")
        (tools / "validate-gate-check.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
        (tools / "phase-close-links.json").write_text("{}\n", encoding="utf-8")
    return tools


class Chain:
    def __init__(self, workdir, tools, quick=False, label=""):
        from . import t0scripts as ts
        self.tools = tools
        self.quick = quick
        self.label = label
        self.steps = []
        self.violations = []
        self.labels = {}
        self.round_n = 0
        self.snap = None
        self.round_commit = None
        self.closed_round = 0
        self.commit07 = None
        self.doc_synced = False
        self.events = []
        self.counter = 0
        self.round_kind = "teljes kör"
        root = workdir / "proj"
        if root.exists():
            shutil.rmtree(root)
        root.mkdir(parents=True)
        self.root = root
        conv = ts.conventions().replace("**Teszt-kategóriák:** unit\n\n",
                                        "**Teszt-kategóriák:** unit\n\n" + ts.DT_HEAD + ROW + "\n")
        files = {"conventions.md": conv, "src/a.py": "A = 1\n", "src/b.py": "B = 1\n", "src/old.py": "O = 1\n",
                 "tests/test_a.py": TEST_FILE, "README.md": "# x\n", ".gitignore": "__pycache__/\nout/\n",
                 "config/redis/ok/password": "secret\n", "specs/roadmap.md": "# Roadmap\n\n## Cycle 01 — x\n",
                 f"{CYCLE}/spec.md": SPEC, f"{CYCLE}/tasks.md": TASKS}
        if not quick:
            files[f"{CYCLE}/plan.md"] = "# Terv\n\n**Telepítést érint:** nem — könyvtár\n"
        for rel, text in files.items():
            self.write(rel, text, label="code")
        _git(root, "init", "-q", "-b", "main")
        _git(root, "add", "-A")
        _git(root, "commit", "-q", "-m", "init")
        _git(root, "switch", "-q", "-c", "feature/cycle-01-x")

    # ── segédek ──
    def log(self, text):
        self.steps.append(text)

    def violate(self, kind, text):
        text = " ⏎ ".join(line.strip() for line in text.splitlines() if line.strip())
        self.violations.append(f"{kind}: {text}")
        self.log(f"!! {kind}: {text}")

    def env(self, extra=None):
        env = {k: v for k, v in os.environ.items() if k not in CI_ENV_KEYS}
        env.update(GIT_ENV, PYTHONDONTWRITEBYTECODE="1", **(extra or {}))
        return env

    def script(self, name, *args, env=None):
        r = subprocess.run([sys.executable, str(self.tools / name), *args], cwd=self.root, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", env=self.env(env), timeout=180)
        self.log(f"$ {name} {' '.join(args)} → {r.returncode}")
        return r

    def write(self, rel, text, label=None):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.encode("utf-8") if isinstance(text, str) else text)
        if label:
            self.labels[rel] = label

    def git(self, *args):
        r = _git(self.root, *args)
        if r.returncode != 0:
            raise Violation(f"DRIVER: git {' '.join(args)}: {r.stderr.strip()[-200:]}")
        return r

    def name(self, prefix):
        self.counter += 1
        return f"{prefix}{self.counter}"

    def head(self):
        return self.git("rev-parse", "HEAD").stdout.strip()

    def code_changed_since(self, rev):
        frame = Frame(self.root, ("HEAD", rev))
        r = self.git("diff", "--name-only", "-z", "--no-renames", rev, "HEAD")
        return [p for p in r.stdout.split("\0") if p and not frame.not_code(p)]

    def main_in_round(self):
        main = self.git("rev-parse", "main").stdout.strip()
        return _git(self.root, "merge-base", "--is-ancestor", main, self.round_commit).returncode == 0

    # ── a lépések ──
    def round(self, write=None, env=None):
        self.round_n += 1
        self.snap = snapshot(self.root)
        self.round_commit = self.head()
        rd = f"{CYCLE}/test-report/validate/round-{self.round_n:02d}"
        r = self.script("run-tests.py", "conventions.md", "--table-source", "conventions", "--round-dir", rd,
                        env=dict(env or {}, **({"CHAIN_WRITE": write} if write else {})))
        if r.returncode != 0:
            raise Violation(f"DRIVER: run-tests rc={r.returncode}: {(r.stdout + r.stderr).strip()[-300:]}")
        if write:
            self.labels[write] = "artifact"
            if "a munkafába írt" in r.stdout and write in r.stdout:
                self.events.append("run:wrote-warning")
        if "nem követett fájlok kerültek" in r.stdout:
            self.events.append("run:untracked-warning")
        report = "# Validálási riport\n\n" + "".join(
            f"## Kör {i} — 2026-10-15 10:{i:02d} — {self.round_kind} — PASS\n\nzöld\n\n"
            for i in range(1, self.round_n + 1))
        self.write(f"{CYCLE}/test-report/validate/validation-report.md", report)
        self.doc_synced = False
        return r

    def _parse_close(self, text):
        untracked, changed, foreign, section = [], False, [], None
        for line in text.splitlines():
            if "nem követett, és a commit nem viszi:" in line:
                section = "u"
                continue
            if "nem követett út áll" in line:
                section = "f"
                continue
            if line.startswith("  - "):
                item = line[4:].strip()
                if section == "u" and item != "…":
                    untracked.append(item)
                elif section == "f":
                    foreign.append(item)
                continue
            section = None
            if "A zöld kör óta változott" in line:
                changed = True
        return untracked, changed, foreign

    def close(self, adds=(), allow_new_round=True):
        """A `07` (quick-flow-ban a `validate-quick-flow`) záró commitja, a megállások teendőjével."""
        adds = list(adds)
        keep = []
        prev_only_untracked = False
        for _attempt in range(6):
            argv = (["--phase", "validate-quick-flow", "--message", "cycle-01: validate-quick-flow"] if self.quick
                    else ["--phase", "07"])
            argv += ["--cycle", CYCLE, "--no-close"]
            for a in dict.fromkeys(adds):
                argv += ["--add", a]
            for k in keep:
                argv += ["--keep", k]
            r = self.script("phase-commit.py", *argv)
            text = r.stdout + r.stderr
            if r.returncode == 0:
                self.closed_round = self.round_n
                self.commit07 = self.head()
                return
            if r.returncode != 1:
                raise Violation(f"DRIVER: phase-commit 07 rc={r.returncode}: {text.strip()[-300:]}")
            untracked, changed, foreign = self._parse_close(text)
            if not (untracked or changed or foreign):
                raise Violation(f"DRIVER: phase-commit 07 ismeretlen megállás: {text.strip()[-300:]}")
            if prev_only_untracked and (untracked or changed):
                self.violate("G3", f"a 07 teendője után újra megállt: {', '.join(untracked) or 'változott kód'}")
            prev_only_untracked = bool(untracked) and not changed and not foreign
            if foreign:
                self.events.append("07:foreign")
                for f in foreign:
                    target = self.root / f.rstrip("/")
                    shutil.rmtree(target) if target.is_dir() else target.unlink(missing_ok=True)
                continue
            if untracked:
                self.events.append("07:untracked")
            if changed:
                self.events.append("07:changed")
            for p in untracked:
                if self.labels.get(p) == "code":
                    adds.append(p)
                else:
                    self.ignore(p)
                    adds.append(".gitignore")
            if changed:
                if not allow_new_round:
                    raise Violation("DRIVER: a 07 változott kódot jelzett, új kör nélkül")
                self.round()
        raise Violation("DRIVER: a 07 hat próbálkozás után sem zárt")

    def ignore(self, path, commit=False):
        gi = self.root / ".gitignore"
        text = gi.read_text(encoding="utf-8") if gi.is_file() else ""
        line = "/" + path
        if line not in text.splitlines():
            gi.write_text(text + ("" if text.endswith("\n") or not text else "\n") + line + "\n", encoding="utf-8")
        if commit:
            self.git("add", ".gitignore")
            self.git("commit", "-q", "-m", "gitignore: tesztfutás terméke")

    def doc08(self):
        if self.quick:
            return
        self.write("docs-generated/system-overview.md", f"# x {self.round_n}\n")
        self.write("README.md", f"# x — {self.round_n}\n")
        self.write(f"{CYCLE}/doc-sync-plan.md", f"# terv {self.round_n}\n")
        for _attempt in range(3):
            r = self.script("phase-commit.py", "--phase", "08", "--cycle", CYCLE, "--no-close")
            if r.returncode == 0:
                self.doc_synced = True
                return
            _u, _c, foreign = self._parse_close(r.stdout + r.stderr)
            if r.returncode != 1 or not foreign:
                break
            self.events.append("08:foreign")
            for f in foreign:
                target = self.root / f.rstrip("/")
                shutil.rmtree(target) if target.is_dir() else target.unlink(missing_ok=True)
        raise Violation(f"DRIVER: phase-commit 08 rc={r.returncode}: {(r.stdout + r.stderr).strip()[-300:]}")

    def _g1_applies(self):
        return (self.closed_round == self.round_n and self.commit07 is not None and self.main_in_round()
                and not self.code_changed_since(self.commit07))

    def _g2(self, label):
        frame = Frame(self.root, ("HEAD", self.round_commit))
        in_commit, in_head = _tree_paths(self.root, self.round_commit), _tree_paths(self.root, "HEAD")
        want = {p: h for p, h in self.snap.items() if not frame.not_code(p)}
        drop = _ignored(self.root, sorted(p for p in want if p not in in_commit and p not in in_head))
        want = {p: h for p, h in want.items() if p not in drop}
        have = head_code(self.root, frame)
        diff = sorted(p for p in set(want) | set(have) if want.get(p) != have.get(p))
        if diff:
            self.violate("G2", f"{label} exit 0, de a HEAD kódja eltér a validálttól: {', '.join(diff[:8])}")

    def fresh(self):
        """→ "ok" | "untracked" | "sync" | "validate"; a G1/G2 mérése."""
        g1 = self._g1_applies()
        r = self.script("pr-round.py", "fresh", CYCLE)
        text = r.stdout + r.stderr
        if r.returncode == 0:
            self._g2("fresh")
            s = self.script("pr-round.py", "skip", CYCLE, "--base", "main")
            if s.returncode != 0 and g1:
                self.violate("G1", f"a skip megállt: {(s.stdout + s.stderr).strip()[-200:]}")
            elif s.returncode == 0:
                self._g2("skip")
            return "ok"
        if r.returncode != 1:
            raise Violation(f"DRIVER: fresh rc={r.returncode}: {text.strip()[-300:]}")
        if g1:
            self.violate("G1", f"a 07 zárt, utána nem változott kód, mégis megállt: {text.strip()[-240:]}")
        if "/as-synchronize-cycle" in text:
            return "sync"
        if "nem követett fájlok voltak" in text:
            if "/as-validate" in text:
                self.violate("G3", "az untracked megállás az /as-validate-et is kéri")
            s = self.script("pr-round.py", "skip", CYCLE, "--base", "main")
            if s.returncode != 1 or "nem követett fájlok" not in s.stdout or "/as-" in s.stdout:
                self.violate("G3", f"a skip nem a nem követett fájlok okát adja: {(s.stdout + s.stderr).strip()[-200:]}")
            v = self.script("vgc_real.py", CYCLE, "--stage", "start", "--folder", "validate",
                            "--conventions", "conventions.md")
            if "újra-validálása elfogadva" in v.stdout:
                self.violate("G3", "a 07 belépője a nem követett fájlt a validálás okának vette")
            line = next((ln for ln in text.splitlines() if "nem követett fájlok voltak" in ln), "")
            files = line.split("nem vitt: ", 1)[-1].strip()
            if "…" in files:
                others = self.git("ls-files", "--others", "--exclude-standard", "-z").stdout.split("\0")
                self.untracked_left = [p for p in others if p in self.snap]
            else:
                self.untracked_left = [f for f in files.split(", ") if f]
            return "untracked"
        return "validate"

    def sync(self):
        self.git("merge", "-q", "--no-edit", "main")

    def finish(self):
        """A lánc vége: kör, záró commit, `08`, `fresh` — a megállások teendőjével, legfeljebb
        `ALLOWED_FINISH` fordulóban; a végén a `fresh` zöld."""
        for _ in range(ALLOWED_FINISH):
            if self.snap is None:
                self.round()
            if self.closed_round != self.round_n:
                self.close()
            if not self.doc_synced:
                self.doc08()
            kind = self.fresh()
            self.events.append(f"fresh:{kind}")
            if kind == "ok":
                return
            if kind == "untracked":
                for p in self.untracked_left:
                    if self.labels.get(p) == "code":
                        self.git("add", "--", p)
                        self.git("commit", "-q", "-m", f"a kód része: {p}")
                    else:
                        self.ignore(p, commit=True)
                again = self.fresh()
                self.events.append(f"fresh:{again}")
                if again != "ok":
                    self.violate("G3", f"az untracked teendő után a fresh: {again}")
                return
            if kind == "sync":
                self.sync()
            self.round()
        raise Violation("DRIVER: a lánc nem zárt")

    # ── a műveletek (a forgatókönyvek és a véletlen sorozatok közösek) ──
    def op_code_new(self, rng=None):
        p = f"src/{self.name('n')}.py"
        self.write(p, f"N = {self.counter}\n", label="code")
        return p

    def op_code_mod(self, rng=None, path=None):
        tracked = sorted(p for p in _tree_paths(self.root, "HEAD") if p.startswith("src/") and (self.root / p).exists())
        if not tracked and path is None:
            return self.op_code_new()
        p = path or (rng.choice(tracked) if rng else tracked[0])
        self.write(p, (self.root / p).read_text(encoding="utf-8") + f"# {self.name('m')}\n", label="code")
        return p

    def op_code_del(self, rng=None):
        tracked = sorted(p for p in _tree_paths(self.root, "HEAD") if p.startswith("src/") and (self.root / p).exists())
        if len(tracked) <= 1:
            return self.op_code_mod(rng)
        p = rng.choice(tracked) if rng else tracked[-1]
        (self.root / p).unlink()
        return p

    def op_artifact(self, rng=None):
        d = f"config/redis/{self.name('u')}-invalid"
        self.write(f"{d}/password", "1234567890123", label="artifact")
        self.write(f"{d}/username", "", label="artifact")
        return d

    def op_artifact_ignored(self, rng=None):
        p = f"out/{self.name('r')}.log"
        self.write(p, "x\n", label="artifact")
        return p

    def op_artifact_specs(self, rng=None):
        p = f"specs/cycle-9{self.name('')}-x/e2e/out.json"
        self.write(p, "{}\n", label="artifact")
        return p

    def op_gitignore(self, rng=None):
        gi = self.root / ".gitignore"
        gi.write_text(gi.read_text(encoding="utf-8") + f"*.tmp{self.name('')}\n", encoding="utf-8")

    def op_round(self, rng=None):
        write = f"tmp-out/{self.name('w')}.log" if rng is not None and rng.random() < 0.4 else None
        self.round(write=write)

    def op_close(self, rng=None):
        if self.snap is None:
            self.round()
        if self.closed_round != self.round_n:
            self.close()

    def op_doc08(self, rng=None):
        if self.closed_round == self.round_n and self.snap is not None and not self.doc_synced:
            self.doc08()

    def op_commit_code(self, rng=None):
        p = self.op_code_mod(rng)
        self.git("add", "--", p)
        self.git("commit", "-q", "-m", f"kézi javítás: {p}")

    def op_reinstall(self, rng=None):
        n = self.name("")
        self.write(".claude/alespec-install.json", json.dumps({"schema": 2, "files": {
            ".claude/scripts/x.py": "0" * 64, ".ci/run.sh": "0" * 64}}))
        self.write(".claude/scripts/x.py", f"# keret {n}\n")
        self.write(".ci/run.sh", f"echo {n}\n")
        self.git("add", "--", ".claude", ".ci")
        self.git("commit", "-q", "-m", "újratelepítés")

    def op_main_sync(self, rng=None):
        """Egy másik ciklus commitja a fő ágon (kicsekkolás nélkül, ideiglenes indexszel — a munkafa
        piszkos lehet), majd a szinkron (merge)."""
        name = f"lib/{self.name('m')}.py"
        blob = _git(self.root, "hash-object", "-w", "--stdin", input="M = 1\n").stdout.strip()
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ, **GIT_ENV, GIT_INDEX_FILE=str(Path(tmp) / "index"))
            run = lambda *a: subprocess.run(["git", *a], cwd=self.root, capture_output=True, text=True,  # noqa: E731
                                            env=env, check=True).stdout.strip()
            run("read-tree", "main")
            run("update-index", "--add", "--cacheinfo", f"100644,{blob},{name}")
            commit = run("commit-tree", run("write-tree"), "-p", "main", "-m", "más ciklus")
        self.git("update-ref", "refs/heads/main", commit)
        self.sync()


RANDOM_OPS = ("op_code_new", "op_code_mod", "op_code_del", "op_artifact", "op_artifact_ignored",
              "op_artifact_specs", "op_gitignore", "op_round", "op_round", "op_close", "op_close",
              "op_doc08", "op_commit_code", "op_reinstall", "op_main_sync")


# ── a forgatókönyvek ─────────────────────────────────────────────────────────

def _expect(ch, cond, text):
    if not cond:
        ch.violate("ESET", text)


def sc_fix_loop(ch):
    """(1) a javító hurok commitolatlan javítása: a kör a módosított munkafán, a `07` viszi."""
    ch.op_code_mod(path="src/a.py")
    ch.round()
    ch.close()
    _expect(ch, "07:untracked" not in ch.events and "07:changed" not in ch.events, "a 07 megállt")
    ch.finish()


def sc_new_source_add(ch):
    """(2) új forrásfájl `--add`-dal."""
    p = ch.op_code_new()
    ch.round()
    ch.close(adds=[p])
    _expect(ch, "07:untracked" not in ch.events, "a 07 megállt az --add ellenére")
    ch.finish()


def sc_new_source_no_add(ch):
    """(3) ugyanaz `--add` nélkül → a `07` megáll, a teendő (`--add`) után zöld."""
    ch.op_code_new()
    ch.round()
    ch.finish()
    _expect(ch, "07:untracked" in ch.events, "a 07 nem állt meg az --add nélküli új forrásfájlon")


def sc_artifact_before(ch):
    """(4) a kör előtt meglévő, nem követett teszttermék → a `07` megáll → `.gitignore` → zöld."""
    ch.op_artifact()
    ch.round()
    ch.finish()
    _expect(ch, "07:untracked" in ch.events, "a 07 nem állt meg a teszttermék miatt")
    _expect(ch, "run:untracked-warning" in ch.events, "a run-tests nem figyelmeztetett a nem követett kódfájlra")


def sc_artifact_during(ch):
    """(5) a futás közben keletkező teszttermék → nem kerül a kódba, a `run-tests.py` ⚠ sora."""
    ch.round(write="tmp-out/run.log")
    ch.finish()
    _expect(ch, "run:wrote-warning" in ch.events, "nincs ⚠ sor a futás alatt írt fájlra")
    _expect(ch, "07:untracked" not in ch.events, "a futás alatti termék a kódba került")


def sc_artifact_ignored_dir(ch):
    """(6) teszttermék egy gitignore-olt mappában — nem kód, nincs megállás."""
    ch.op_artifact_ignored()
    ch.round()
    ch.finish()
    _expect(ch, "07:untracked" not in ch.events, "a gitignore-olt termék megállította a 07-et")


def sc_artifact_specs(ch):
    """(7) teszttermék a `specs/` alatt → a `07` megáll (idegen út), törlés után zöld."""
    ch.op_artifact_specs()
    ch.round()
    ch.finish()
    _expect(ch, "07:foreign" in ch.events, "a 07 nem állt meg az idegen specs/ úton")


def sc_modified_after(ch):
    """(8) követett fájl módosítva a zöld kör után → a `07` megáll, új kör, zöld; és a `07` után
    commitolt kódváltozás → a `fresh` megáll, új kör."""
    ch.round()
    ch.op_code_mod(path="src/a.py")
    ch.close()
    _expect(ch, "07:changed" in ch.events, "a 07 nem állt meg a változott fájlon")
    ch.doc08()
    ch.op_commit_code()
    _expect(ch, ch.fresh() == "validate", "a 07 után commitolt kódváltozásra a fresh nem a validálást kérte")
    ch.round()
    ch.finish()


def sc_deleted_after(ch):
    """(9) követett fájl törölve a zöld kör után (a `07` viszi → új kör); a változata: a ciklusvég
    előtt törölve és gitignore-olva → a `fresh` `exit 1`."""
    ch.round()
    ch.op_code_del()
    ch.close()
    _expect(ch, "07:changed" in ch.events, "a 07 nem állt meg a törölt fájlon")
    ch.finish()
    ch.git("rm", "-q", "src/b.py")
    ch.ignore("src/b.py", commit=True)
    ch.git("commit", "-q", "--allow-empty", "-m", "törölve")
    _expect(ch, ch.fresh() == "validate", "a törölt és gitignore-olt követett fájl elrejtőzött")


def sc_racy(ch):
    """(10) azonos időben, azonos méretre módosított fájl (a „racy” eset, kikényszerítve: a fájl és a
    valódi index ideje egyenlő, a `ctime` nem számít, és a kör elejének `git status`-a nem írhatja
    újra az indexet — mint amikor egy párhuzamos git-folyamat tartja a zárat)."""
    ch.git("config", "core.trustctime", "false")
    ch.git("config", "core.checkStat", "minimal")
    ch.write("src/r.py", "R = 1\n", label="code")
    f = ch.root / "src" / "r.py"
    past = (int(f.stat().st_mtime) - 30) * 10**9
    os.utime(f, ns=(past, past))
    ch.git("add", "--", "src/r.py")
    ch.git("commit", "-q", "-m", "r.py")
    f.write_text("R = 2\n", encoding="utf-8")
    os.utime(f, ns=(past, past))
    index = ch.root / ".git" / "index"
    os.utime(index, ns=(past, past))
    ch.round(env={"GIT_OPTIONAL_LOCKS": "0"})
    ch.finish()


def sc_gitignore_only(ch):
    """(11) csak `.gitignore`-változás a `07` és a ciklusvég között → zöld, új kör nélkül."""
    ch.round()
    ch.close()
    ch.doc08()
    ch.op_gitignore()
    ch.git("add", ".gitignore")
    ch.git("commit", "-q", "-m", "gitignore")
    _expect(ch, ch.fresh() == "ok", "a .gitignore-változás megállította a ciklusvéget")


def sc_reinstall(ch):
    """(12) újratelepítés (a nyilvántartás `files`-a) a `07` és a ciklusvég között → zöld."""
    ch.round()
    ch.close()
    ch.doc08()
    ch.op_reinstall()
    _expect(ch, ch.fresh() == "ok", "az újratelepítés megállította a ciklusvéget")


def sc_doc_sync_files(ch):
    """(13) a `08` `README*`-je és `docs-generated/`-je → zöld."""
    ch.round()
    ch.close()
    ch.doc08()
    _expect(ch, ch.fresh() == "ok", "a 08 fájljai megállították a ciklusvéget")


def sc_names(ch):
    """(14) szóközös és ékezetes fájlnév: egy új forrásfájl (`--add`) és egy teszttermék."""
    ch.write("src/é fájl.py", "E = 1\n", label="code")
    ch.write("config/x y/ő jelszó.txt", "p\n", label="artifact")
    ch.round()
    ch.close(adds=["src/é fájl.py"])
    ch.finish()
    _expect(ch, "07:untracked" in ch.events, "a 07 nem állt meg az ékezetes teszttermék miatt")


def sc_exec_bit(ch):
    """(15) a végrehajthatósági bit változása a kör után — nem kódváltozás."""
    ch.round()
    os.chmod(ch.root / "src" / "a.py", 0o755)
    ch.close()
    _expect(ch, "07:changed" not in ch.events, "a végrehajthatósági bit változásnak számított")
    ch.finish()


def sc_crlf(ch):
    """(16) CRLF-sorvégű fájlok `core.autocrlf` mellett."""
    ch.git("config", "core.autocrlf", "true")
    for p in _tree_paths(ch.root, "HEAD"):
        (ch.root / p).unlink()
    ch.git("checkout", "--", ".")
    ch.write("src/c.py", "C = 1\r\nD = 2\r\n", label="code")
    ch.round()
    ch.close(adds=["src/c.py"])
    ch.finish()


def sc_main_sync(ch):
    """(17) a fő ág behozása utáni újravalidálás."""
    ch.round()
    ch.close()
    ch.doc08()
    ch.op_main_sync()
    _expect(ch, ch.fresh() == "validate", "a szinkron után a fresh nem a validálást kérte")
    ch.round()
    ch.finish()


def sc_no_tree(ch):
    """(18) a kör fája nincs meg (másik gépen készült kör): az új képlettel egyező ujjlenyomat → zöld;
    a régi képlettel (`fingerprint_version` nélkül, eltérő ujjlenyomat) → megáll, új kör, zöld."""
    ch.round()
    res = ch.root / CYCLE / "test-report" / "validate" / f"round-{ch.round_n:02d}" / "results.json"
    data = json.loads(res.read_text(encoding="utf-8"))
    data["code_tree"] = "1" * 40
    res.write_text(json.dumps(data), encoding="utf-8")
    ch.close()
    ch.doc08()
    _expect(ch, ch.fresh() == "ok", "fa nélkül, egyező új képlettel a fresh nem zöld")
    ch.round()
    res = ch.root / CYCLE / "test-report" / "validate" / f"round-{ch.round_n:02d}" / "results.json"
    data = json.loads(res.read_text(encoding="utf-8"))
    data.update(code_tree="1" * 40, code_fingerprint="0" * 64)
    data.pop("fingerprint_version", None)
    res.write_text(json.dumps(data), encoding="utf-8")
    r = ch.script("pr-round.py", "fresh", CYCLE)
    _expect(ch, r.returncode == 1 and "korábbi képletével" in r.stdout and "/as-validate" in r.stdout,
            f"a régi képlettel, fa nélkül a fresh nem a régi képletet nevezte meg: {r.stdout.strip()[-200:]}")
    ch.round()
    ch.finish()


def sc_quick_flow(ch):
    """(19) quick-flow: a `validate-quick-flow` záró commitja, egy teszttermékkel."""
    ch.op_artifact()
    ch.round()
    ch.finish()
    _expect(ch, "07:untracked" in ch.events, "a validate-quick-flow nem állt meg a teszttermék miatt")


def sc_pr_skip(ch):
    """(20) PR-út: a `skip` a `07` + `08` után kihagyható (a `fresh` mellett mérve)."""
    ch.round()
    ch.close()
    ch.doc08()
    r = ch.script("pr-round.py", "skip", CYCLE, "--base", "main")
    _expect(ch, r.returncode == 0, f"a skip nem zöld: {(r.stdout + r.stderr).strip()[-200:]}")
    if r.returncode == 0:
        ch._g2("skip")


def sc_project_case(ch):
    """(21) a projekt pontos alakja: `config/redis/<x>-invalid/{password,username}` (13 és 0 bájt),
    a kör előtt keletkezve, a `HEAD`-ben egy testvér-mappa követett."""
    ch.write("config/redis/user-credentails-invalid/password", "1234567890123", label="artifact")
    ch.write("config/redis/user-credentails-invalid/username", "", label="artifact")
    ch.round()
    ch.finish()
    _expect(ch, "07:untracked" in ch.events, "a 07 nem állt meg a projekt-eset termékén")


def sc_support_round(ch):
    """(22) segédkód-ciklus: a `conventions.md` segédkód-szakasza a fő ágon, a ciklus csak a `mocks/`-ot
    változtatja → a zöld segédkód-kör után a `fresh` (és a `skip`) zöld, a `HEAD` kódja a validált (G2);
    utána egy `src/` változás → a `fresh` megáll, a segédkód-kör nem érvényes."""
    from . import t0scripts as ts
    ch.git("switch", "-q", "main")
    ch.write("conventions.md", (ch.root / "conventions.md").read_text(encoding="utf-8") + "\n" + ts.SUPPORT)
    ch.write("mocks/m.py", "M = 1\n", label="code")
    ch.git("add", "-A")
    ch.git("commit", "-q", "-m", "a segédkód-szakasz")
    ch.git("switch", "-q", "feature/cycle-01-x")
    ch.git("merge", "-q", "--no-edit", "main")
    ch.round_kind = "segédkód-kör"
    ch.write("mocks/m.py", "M = 2\n", label="code")
    ch.finish()
    _expect(ch, ch.events[-1:] == ["fresh:ok"], f"a segédkód-kör után a fresh nem zöld: {ch.events}")
    ch.op_code_mod(path="src/a.py")
    ch.git("add", "-A")
    ch.git("commit", "-q", "-m", "termék")
    r = ch.script("pr-round.py", "fresh", CYCLE)
    _expect(ch, r.returncode == 1 and "segédkód-kör" in r.stdout,
            f"termék-változás után a fresh nem állt meg a segédkód-körön: {(r.stdout + r.stderr).strip()[-240:]}")


SCENARIOS = [
    ("fix-loop", sc_fix_loop, False), ("new-source-add", sc_new_source_add, False),
    ("new-source-no-add", sc_new_source_no_add, False), ("artifact-before-round", sc_artifact_before, False),
    ("artifact-during-run", sc_artifact_during, False), ("artifact-ignored-dir", sc_artifact_ignored_dir, False),
    ("artifact-specs", sc_artifact_specs, False), ("modified-after", sc_modified_after, False),
    ("deleted-after", sc_deleted_after, False), ("racy", sc_racy, False),
    ("gitignore-only", sc_gitignore_only, False), ("reinstall", sc_reinstall, False),
    ("doc-sync-files", sc_doc_sync_files, False), ("names", sc_names, False),
    ("exec-bit", sc_exec_bit, False), ("crlf", sc_crlf, False), ("main-sync", sc_main_sync, False),
    ("no-tree", sc_no_tree, False), ("quick-flow", sc_quick_flow, True), ("pr-skip", sc_pr_skip, False),
    ("project-case", sc_project_case, False), ("support-round", sc_support_round, False),
]
# A régi scriptekkel (a javítás előtt) pirosnak kell lennie — a próba a hibát valóban megfogja.
OLD_MUST_FAIL = ("new-source-no-add", "artifact-before-round", "racy", "project-case")


def run_scenario(name, workdir, tools):
    fn, quick = next((f, q) for n, f, q in SCENARIOS if n == name)
    ch = Chain(workdir, tools, quick=quick, label=name)
    try:
        fn(ch)
    except Violation as exc:
        ch.violations.append(str(exc))
    return ch


def run_seed(seed, workdir, tools):
    rng = random.Random(seed)
    ch = Chain(workdir, tools, quick=rng.random() < 0.15, label=f"seed {seed}")
    ops = [rng.choice(RANDOM_OPS) for _ in range(rng.randint(3, 8))]
    ch.log(f"mag {seed}: {' '.join(ops)}" + (" (quick-flow)" if ch.quick else ""))
    try:
        for op in ops:
            getattr(ch, op)(rng)
        ch.finish()
    except Violation as exc:
        ch.violations.append(str(exc))
    return ch


# ── a T0-esetek ──────────────────────────────────────────────────────────────

def _tools(ctx):
    return keret(ctx.workdir / "keret", ROOT / "prompts" / "scripts", ROOT / "prompts" / "lang")


def _report(ctx, chains):
    problems = []
    for ch in chains:
        if ch.violations:
            ctx.log(f"── {ch.label}: " + " | ".join(ch.violations))
            for s in ch.steps:
                ctx.log("   " + s)
            problems.append(f"{ch.label}: {ch.violations[0]}")
    return Result("fail", "; ".join(problems)[:300]) if problems else Result("pass")


def _scenario_case(name):
    def run(ctx):
        return _report(ctx, [run_scenario(name, ctx.workdir, _tools(ctx))])
    return run


def _seed_case(start):
    def run(ctx):
        tools = _tools(ctx)
        return _report(ctx, [run_seed(s, ctx.workdir, tools) for s in range(start, min(start + SEED_CHUNK, SEEDS + 1))])
    return run


CASES = ([(f"fingerprint-chain/{n}", _scenario_case(n)) for n, _f, _q in SCENARIOS]
         + [(f"fingerprint-chain/random-{s:03d}", _seed_case(s)) for s in range(1, SEEDS + 1, SEED_CHUNK)])


# ── a saját belépési pont: visszajátszás ─────────────────────────────────────

def _old_tools(base, rev):
    src = base / "src"
    src.mkdir(parents=True, exist_ok=True)
    arch = subprocess.run(["git", "-C", str(ROOT), "archive", rev, "prompts/scripts", "prompts/lang"],
                          capture_output=True, check=True)
    subprocess.run(["tar", "-x", "-C", str(src)], input=arch.stdout, check=True)
    return keret(base / "keret", src / "prompts" / "scripts", src / "prompts" / "lang")


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(prog="python3 -m tests.lib.t0chain", description=__doc__.splitlines()[0])
    ap.add_argument("--seed", type=int, action="append", default=[], help="egy véletlen sorozat magja (ismételhető)")
    ap.add_argument("--seeds", help="magok tartománya, pl. 1-300")
    ap.add_argument("--case", action="append", default=[], help="egy forgatókönyv neve (ismételhető; `all` = mind)")
    ap.add_argument("--old", help="a scriptek egy régi revízióból (`git archive`), pl. 3723a7e")
    ap.add_argument("--verbose", action="store_true", help="a lépések kiírása zöld futásnál is")
    args = ap.parse_args(argv)
    names = [n for n, _f, _q in SCENARIOS] if "all" in args.case else args.case
    if args.seeds:
        lo, hi = (int(x) for x in args.seeds.split("-"))
        args.seed += list(range(lo, hi + 1))
    base = Path(tempfile.mkdtemp(prefix="alespec-chain-"))
    try:
        tools = _old_tools(base, args.old) if args.old else keret(base / "keret", ROOT / "prompts" / "scripts",
                                                                 ROOT / "prompts" / "lang")
        bad = 0
        jobs = [("eset " + n, lambda n=n: run_scenario(n, base, tools)) for n in names]
        jobs += [(f"mag {s}", lambda s=s: run_seed(s, base, tools)) for s in args.seed]
        for label, job in jobs:
            ch = job()
            status = "PIROS" if ch.violations else "zöld"
            print(f"{status}: {label}" + (f" — {ch.violations[0]}" if ch.violations else ""))
            if ch.violations or args.verbose:
                for s in ch.steps:
                    print("   " + s)
            bad += bool(ch.violations)
        return 1 if bad else 0
    finally:
        shutil.rmtree(base, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
