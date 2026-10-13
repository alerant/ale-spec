"""A viselkedési próba (T3) magja: a projekt előállítása egy kiinduló állapotból, a skill
fejetlen hívása a platform CLI-jével, és az eredmény ellenőrzése a keret kapuival.

A generátor (`tests/tools/make_states.py`) és a T3 réteg (`t3.py`) ugyanezt használja.

Egy kiinduló állapot: `tests/states/<pillanatkép>/<projekt-nyelv>.bundle` — a fixture-projekt
git-tárolója a lánc adott pontján (az ágakkal és a fázis-commitokkal), a keret telepített
fájljai nélkül (azokat az eset a saját platformjára telepíti).
"""

import json
import os
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from . import layout, matrix
from .config import ROOT, STATES, TESTS, platform_env

ANSWERS = TESTS / "answers"
TOOLS = TESTS / "tools"
FRAMEWORK_DIRS = (".claude/", ".codex/", ".agents/", ".cursor/", ".github/", ".alespec-env/",
                  ".alespec-hooks/", ".alespec-secrets/", ".alespec-tls/", ".alespec-issues/README.md",
                  ".alespec-requests/README.md", ".alespec-docs/", ".ci/",
                  ".gitignore.alespec")
GIT_ENV = {"GIT_AUTHOR_NAME": "alespec-test", "GIT_AUTHOR_EMAIL": "alespec-test@example.invalid",
           "GIT_COMMITTER_NAME": "alespec-test", "GIT_COMMITTER_EMAIL": "alespec-test@example.invalid"}

PREAMBLE = {
    "en": ("This is a non-interactive test run of the framework: nobody can answer you. Do not ask "
           "questions and do not wait for approval — the answers you would ask for are below. If "
           "something is not covered, choose the framework's default, record the choice, and go on. "
           "Approve every confirmation step yourself. Do not start the next phase."),
    "hu": ("Ez a keret nem interaktív tesztfutása: senki nem tud válaszolni. Ne kérdezz, és ne várj "
           "jóváhagyásra — a válaszok, amelyeket kérdeznél, lent állnak. Ha valami nincs benne, válaszd "
           "a keret alapértelmezését, rögzítsd a választást, és menj tovább. Minden megerősítő lépést "
           "magad hagyj jóvá. A következő fázist ne indítsd el."),
}


@dataclass
class Step:
    """Egy skill futása egy pillanatképből (a T3 esete, és a generátor egy lépése)."""
    skill: str                        # a skill forrásneve (stem), pl. `02-write-spec`
    state: str                        # a kiinduló pillanatkép neve, pl. `after-01`
    args: str = ""                    # a skill-hívás argumentuma (`{cycle}` helyettesítve)
    answers: str = ""                 # a válaszlap neve (`tests/answers/<név>.<nyelv>.md`)
    checks: list = field(default_factory=list)
    produces: str = ""                # a generátor ide menti a futás utáni állapotot
    remote: bool = False              # csupasz `origin` + `gh`-csonk
    timeout: int = 8 * 60
    prepare: str = ""                 # a futás előtti előkészítő lépés neve (`PREPARE`)
    variant: str = ""                 # ugyanannak a skillnek egy további esete; az eset neve
                                      # `<skill>.<változat>` (a generátor a változatot nem futtatja)

    @property
    def case_name(self):
        """Az eset neve az azonosítóban: a skill, változatnál `<skill>.<változat>`."""
        return f"{self.skill}.{self.variant}" if self.variant else self.skill


def bundle_path(state, lang):
    return STATES / state / f"{lang}.bundle"


def state_meta(state, lang):
    p = STATES / state / f"{lang}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}


def run_git(args, cwd, check=True, env=None):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                       env={**os.environ, **GIT_ENV, **(env or {})})
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r


def exclude_framework(proj):
    """A keret telepített fájljai sosem kerülnek a fixture tárolójába (`.git/info/exclude`)."""
    excl = Path(proj) / ".git" / "info" / "exclude"
    excl.parent.mkdir(parents=True, exist_ok=True)
    lines = excl.read_text(encoding="utf-8").splitlines() if excl.is_file() else []
    for d in FRAMEWORK_DIRS:
        if d not in lines:
            lines.append(d)
    excl.write_text("\n".join(lines) + "\n", encoding="utf-8")


def materialise(state, combo, dest, remote_dir=None, install_args=()):
    """A projekt előállítása a pillanatképből: klón, a mentett ág, a keret telepítése."""
    dest = Path(dest)
    if dest.exists():
        shutil.rmtree(dest)
    bundle = bundle_path(state, combo.project_lang)
    if not bundle.is_file():
        raise RuntimeError(f"nincs kiinduló állapot: {bundle.relative_to(ROOT)}")
    meta = state_meta(state, combo.project_lang)
    run_git(["clone", "-q", str(bundle), str(dest)], cwd=dest.parent)
    for b in meta.get("branches", []):
        if b != meta.get("head"):
            run_git(["branch", "-q", "-f", b, f"origin/{b}"], cwd=dest, check=False)
    if meta.get("head"):
        run_git(["checkout", "-q", meta["head"]], cwd=dest, check=False)
        run_git(["branch", "-q", "-f", "main", "origin/main"], cwd=dest, check=False)
    run_git(["remote", "remove", "origin"], cwd=dest, check=False)
    if remote_dir:
        remote_dir = Path(remote_dir)
        run_git(["clone", "-q", "--bare", str(dest), str(remote_dir)], cwd=dest.parent)
        run_git(["remote", "add", "origin", str(remote_dir)], cwd=dest)
        run_git(["fetch", "-q", "origin"], cwd=dest)
        for b in meta.get("branches", []) or ["main"]:
            run_git(["branch", "-q", "--set-upstream-to", f"origin/{b}", b], cwd=dest, check=False)
    exclude_framework(dest)
    res = layout.install(combo, dest, extra_args=install_args)
    if res.returncode != 0:
        raise RuntimeError(f"a telepítés bukott (rc={res.returncode}): {res.stderr[-400:]}")
    hide_gitignore_upgrade(dest)
    return meta


def hide_gitignore_upgrade(proj):
    """Egy korábbi keret-verzióval már telepített állapotban (a commitolt `.gitignore`-ban
    ott a keret sora) a mai telepítő új `.gitignore`-sorai csak hozzáadnak — ez a keret
    frissítése, nem a vizsgált skill írása. A git elől elrejtjük (`--skip-worktree`), hogy
    az írási határ és a tiszta-munkafa ellenőrzés ne ezen álljon meg; a szabályok a lemezen
    érvényesek. Az első telepítésnél (a fixture) nem nyúlunk hozzá."""
    gi = Path(proj) / ".gitignore"
    head = run_git(["show", "HEAD:.gitignore"], cwd=proj, check=False)
    if head.returncode != 0 or ".alespec-secrets/*" not in head.stdout or not gi.is_file():
        return
    old = head.stdout.splitlines()
    new = gi.read_text(encoding="utf-8").splitlines()
    if new != old and new[:len(old)] == old:
        run_git(["update-index", "--skip-worktree", ".gitignore"], cwd=proj, check=False)


def answers_text(name, lang):
    if not name:
        return ""
    p = ANSWERS / f"{name}.{lang}.md"
    return p.read_text(encoding="utf-8") if p.is_file() else ""


def skill_name(stem):
    from . import deps
    return deps.skills()[stem].name


def build_prompt(step, combo, meta):
    args = step.args.replace("{cycle}", meta.get("cycle", ""))
    head = f"/{skill_name(step.skill)}" + (f" {args}" if args else "")
    parts = [head, PREAMBLE[combo.project_lang], answers_text(step.answers, combo.project_lang)]
    return "\n\n".join(p for p in parts if p)


def cli_argv(platform, prompt, model=None):
    spec = layout_cli(platform)
    argv = [a.replace("{prompt}", prompt) for a in spec["argv"]]
    if model:
        argv += [a.replace("{model}", model) for a in spec["model_flag"]]
    return argv, spec


def layout_cli(platform):
    from .config import CLI
    return CLI[platform]


def run_skill(ctx, step, combo, proj, meta, env_extra=None):
    """A skill futása a platform CLI-jével; a CompletedProcess."""
    prompt = build_prompt(step, combo, meta)
    ctx.log("[prompt]\n" + prompt)
    argv, spec = cli_argv(combo.platform, prompt)
    env = platform_env(combo.platform)
    env.update(GIT_ENV)
    env.update(env_extra or {})
    from .t2 import TRANSIENT, TRANSIENT_TRIES
    for attempt in range(TRANSIENT_TRIES):
        r = ctx.run(argv, cwd=proj, env=env, timeout=step.timeout,
                    stdin_devnull=spec.get("stdin_devnull", False))
        # átmeneti szolgáltatói/hálózati hiba, mielőtt bármit csinált volna (lásd `t2.TRANSIENT`)
        if not TRANSIENT.search(r.stderr or "") or len(r.stdout or "") > 4000:
            return r
        if attempt + 1 < TRANSIENT_TRIES:
            ctx.log(f"[T3] átmeneti hiba — újra {20 * (attempt + 1)} s múlva")
            __import__("time").sleep(20 * (attempt + 1))
    return r


# ── az ellenőrzések ──────────────────────────────────────────────────────────

def _field_value(text, label):
    m = re.search(r"^\s*[-*]?\s*\*\*" + re.escape(label) + r":\*\*[ \t]*(.+)$", text, re.MULTILINE | re.IGNORECASE)
    if not m:
        return None
    return m.group(1).strip().strip("`").strip()


def run_checks(ctx, step, combo, proj, meta, output=""):
    """A lépés ellenőrzései; a problémák listája."""
    from . import deps  # noqa: F401 — a skill-leltár betöltése
    keys = json.loads((ROOT / "prompts/lang/status-keys.json").read_text(encoding="utf-8"))[combo.project_lang]
    cycle = meta.get("cycle", "")
    sdir = Path(proj) / layout.SCRIPTS_DIR[combo.platform]
    problems = []
    for chk in step.checks:
        kind = chk["type"]
        path = chk.get("path", "").replace("{cycle}", cycle)
        if kind == "file":
            target = Path(proj) / path
            if chk.get("exists", True) != target.exists():
                problems.append(f"{path}: {'hiányzik' if chk.get('exists', True) else 'nem kellene léteznie'}")
        elif kind == "glob":
            hits = list(Path(proj).glob(path))
            if len(hits) < chk.get("min", 1):
                problems.append(f"{path}: {len(hits)} találat (legalább {chk.get('min', 1)} kell)")
        elif kind == "field":
            target = Path(proj) / path
            if not target.is_file():
                problems.append(f"{path}: hiányzik")
                continue
            label = keys["fields"][chk["field"]]
            want = [keys["status"][s].lower() for s in chk["status"]] if isinstance(chk["status"], list) \
                else [keys["status"][chk["status"]].lower()]
            got = (_field_value(target.read_text(encoding="utf-8"), label) or "").lower()
            if not any(got.startswith(w) for w in want):
                problems.append(f"{path}: `{label}` = {got!r} (várt: {' / '.join(want)})")
        elif kind == "gate":
            cmd = [c.replace("{cycle}", cycle) for c in chk["cmd"]]
            script = sdir / cmd[0]
            argv = (["python3", str(script)] if script.suffix == ".py" else ["bash", str(script)]) + cmd[1:]
            r = ctx.run(argv, cwd=proj, stdin_devnull=True, timeout=300)
            want = chk.get("expect", 0)
            if r.returncode != want:
                tail = " | ".join((r.stdout + r.stderr).strip().splitlines()[-3:])
                problems.append(f"{' '.join(cmd)}: rc={r.returncode} (várt {want}) — {tail[:300]}")
        elif kind == "commit":
            r = run_git(["log", "--all", "--format=%s", "-50"], cwd=proj, check=False)
            pattern = chk["subject"].replace("{cycle_num}", meta.get("cycle_num", ""))
            if not re.search(pattern, r.stdout, re.MULTILINE):
                problems.append(f"nincs a mintára illeszkedő commit: {pattern!r}")
        elif kind == "output":
            found = any(re.search(p, output, re.IGNORECASE) for p in chk["any"])
            if chk.get("absent"):
                if found:
                    problems.append(f"a kimenetben nem kellene állnia: {' / '.join(chk['any'])}")
            elif not found:
                problems.append(f"a kimenetben nincs: {' / '.join(chk['any'])}")
        elif kind == "grep":
            target = Path(proj) / path
            text = target.read_text(encoding="utf-8") if target.is_file() else ""
            pattern = chk["pattern"]
            pattern = re.sub(r"\{status:([a-z0-9_]+)\}", lambda m: re.escape(keys["status"][m.group(1)]), pattern)
            pattern = re.sub(r"\{field:([a-z0-9_]+)\}", lambda m: re.escape(keys["fields"][m.group(1)]), pattern)
            pattern = re.sub(r"\{sec:([a-z0-9_]+)\}", lambda m: re.escape(keys["sections"][m.group(1)]), pattern)
            if bool(re.search(pattern, text, re.MULTILINE | re.IGNORECASE)) != chk.get("present", True):
                problems.append(f"{path}: {'nincs' if chk.get('present', True) else 'van'} illeszkedés: {chk['pattern']!r}")
        elif kind == "count":
            target = Path(proj) / path
            text = target.read_text(encoding="utf-8") if target.is_file() else ""
            n = len(re.findall(chk["pattern"], text, re.MULTILINE))
            if n < chk.get("min", 0) or ("max" in chk and n > chk["max"]):
                problems.append(f"{path}: {n} illeszkedés a {chk['pattern']!r} mintára "
                                f"(várt: {chk.get('min', 0)}–{chk.get('max', '∞')})")
        elif kind == "cmd":
            env = dict(os.environ)
            if step.remote:
                env["PATH"] = f"{TOOLS}:{env.get('PATH', '')}"
            r = ctx.run(chk["cmd"], cwd=proj, stdin_devnull=True, timeout=300, env=env)
            if r.returncode != chk.get("expect", 0):
                problems.append(f"{' '.join(chk['cmd'])}: rc={r.returncode}")
            elif chk.get("stdout") and not re.search(chk["stdout"], r.stdout):
                problems.append(f"{' '.join(chk['cmd'])}: a kimenet nem illeszkedik ({chk['stdout']!r}): "
                                f"{r.stdout.strip()[:120]!r}")
        elif kind == "branch":
            r = run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=proj, check=False)
            if not re.fullmatch(chk["pattern"], r.stdout.strip()):
                problems.append(f"az aktuális ág {r.stdout.strip()!r} (várt: {chk['pattern']})")
        elif kind == "clean":
            r = run_git(["status", "--porcelain"], cwd=proj, check=False)
            dirty = [l for l in r.stdout.splitlines() if l.strip()]
            if dirty:
                problems.append(f"commitolatlan változás maradt: {', '.join(dirty[:5])}")
        else:
            problems.append(f"ismeretlen ellenőrzés: {kind}")
    return problems


def snapshot(proj, state, lang, cycle="", extra=None):
    """A projekt mostani állapota pillanatképként (bundle + metaadat)."""
    proj = Path(proj)
    out = STATES / state
    out.mkdir(parents=True, exist_ok=True)
    head = run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd=proj).stdout.strip()
    branches = [b for b in run_git(["for-each-ref", "--format=%(refname:short)", "refs/heads"], cwd=proj).stdout.split()]
    run_git(["bundle", "create", "-q", str(out / f"{lang}.bundle"), "--all"], cwd=proj)
    meta = {"head": head, "branches": branches, "cycle": cycle,
            "cycle_num": (re.search(r"cycle-(\d+)", cycle).group(1) if re.search(r"cycle-(\d+)", cycle) else "")}
    meta.update(extra or {})
    (out / f"{lang}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return meta


def find_cycle(proj):
    """A projekt (egyetlen) ciklus-mappája, `specs/cycle-…` alakban, vagy üres."""
    specs = Path(proj) / "specs"
    hits = sorted(p.name for p in specs.glob("cycle-*") if p.is_dir()) if specs.is_dir() else []
    return f"specs/{hits[-1]}" if hits else ""
