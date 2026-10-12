"""T0/scripts — a keret scriptjeinek ágai, token nélkül, eldobható git-tárolóban.

Minden eset a repó `prompts/scripts/` alatti scriptjét hívja (a nyelvi tábla a repó magyar
szelete), egy ideiglenes projektben: `conventions.md`, szükség szerint ciklusmappa, git
(vagy No-VCS), csupasz helyi távoli. Az esetek a kimenet kódját és a szövegét mérik — a
megállás mellett a javaslatot és a kimásolható parancsot is (`/as-…`, `--keep`, a script
hívása).

  T0/scripts/<script>/<eset>
"""

import json
import os
import subprocess
import sys
from pathlib import Path

from .cases import Case, Result
from .config import ROOT

SCRIPTS = ROOT / "prompts" / "scripts"
GIT_ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@t"}

# ── a minta-`conventions.md` darabjai ────────────────────────────────────────

MARKER = "**Konvenciók formátuma:** 2\n\n"
GIT = "## Git és branching konvenciók\n\n- **Verziókezelő:** git\n- **Fő branch:** `main`\n" \
      "- **Branch-elnevezési stratégia (BD8):** `feature/cycle-NN-<name>`\n\n"
NO_VCS = "## Git és branching konvenciók\n\n- **Verziókezelő:** NINCS verziókezelő (se GIT, se más), " \
         "és nem is lesz.\n\n"
ARCH = "## Architektúra\n\nnincs előírás\n\n"
RM = ("## Review and merge\n\n- **PR submission:** {pr}\n- **SDD mode:** isolated\n"
      "- **Skip PR validation if unchanged:** {skip}\n- **Notification channel:** none\n\n")
DEPLOY = ("## Deploy a teszt-környezetre\n\n**Deploy állapota:** `{dev}`\n\n### Próba-telepítés\n\n"
          "**Telepítési fájlok:** `deploy/**`\n**Próba-telepítés állapota:** `{trial}`\n"
          "**Próba-telepítés módja:** {mode}\n\n")
TLS = "## HTTPS és tanúsítványok\n\n**HTTPS mindenhol:** {https}\n**Helyi tanúsítványok:** `local-tls.py`\n\n"
TESTS = ("## Teszt-futtatás\n\n**Teszt-kategóriák:** unit\n\n")


def conventions(marker=True, vcs=True, arch=ARCH, pr="no", skip="no", dev="not-needed — nincs",
                trial="not-needed — nincs", mode="—", https="nem — helyi"):
    return ("# Projekt konvenciók\n\n" + (MARKER if marker else "") + (GIT if vcs else NO_VCS) + arch
            + RM.format(pr=pr, skip=skip) + DEPLOY.format(dev=dev, trial=trial, mode=mode)
            + TLS.format(https=https) + TESTS)


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                          env=dict(os.environ, **GIT_ENV))


def project(ctx, conv_text, vcs=True, cycle=None, files=None, remote=False, branch=None):
    """Egy ideiglenes projekt: (útvonal). A `files` {út: tartalom}."""
    root = ctx.workdir / "proj"
    root.mkdir(parents=True, exist_ok=True)
    (root / "conventions.md").write_text(conv_text, encoding="utf-8")
    if cycle:
        (root / "specs" / cycle).mkdir(parents=True, exist_ok=True)
    for rel, text in (files or {}).items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    if vcs:
        git(root, "init", "-q", "-b", "main")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "init")
        if remote:
            bare = ctx.workdir / "remote.git"
            subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
            git(root, "remote", "add", "origin", str(bare))
            git(root, "push", "-q", "origin", "main")
        if branch:
            git(root, "switch", "-q", "-c", branch)
    return root


def script(ctx, name, *args, cwd, env=None):
    full_env = dict(os.environ, **GIT_ENV)
    for k in ("AS_CI_RUN", "CI", "GITHUB_ACTIONS", "TF_BUILD", "GITLAB_CI", "JENKINS_URL",
              "BUILDKITE", "CIRCLECI"):
        full_env.pop(k, None)
    full_env.update(env or {})
    return ctx.run([sys.executable, str(SCRIPTS / name), *args], cwd=cwd, env=full_env,
                   stdin_devnull=True, timeout=120)


def expect(r, code, *needles, problems, label):
    text = (r.stdout or "") + (r.stderr or "")
    if r.returncode != code:
        problems.append(f"{label}: rc={r.returncode} (várt {code}) — {text.strip()[-240:]}")
        return
    for n in needles:
        if n not in text:
            problems.append(f"{label}: a kimenetben nincs: {n!r} — {text.strip()[-240:]}")


def done(ctx, problems):
    for p in problems:
        ctx.log(p)
    return Result("fail", problems[0][:300]) if problems else Result("pass")


# ── main-ahead-check — a fázis belépője ──────────────────────────────────────

def _mac_old_format(skill, env=None):
    def run(ctx):
        root = project(ctx, conventions(marker=False))
        r = script(ctx, "main-ahead-check.py", "--skill", skill, cwd=root, env=env)
        problems = []
        expect(r, 1, "/as-project-setup frissítés", "Javaslat", problems=problems, label=skill)
        return done(ctx, problems)
    return run


def _mac_suspended(vcs):
    def run(ctx):
        cyc = "cycle-03-x"
        root = project(ctx, conventions(vcs=vcs), vcs=vcs, cycle=cyc,
                       files={f"specs/{cyc}/suspended.md": "# felfüggesztve\n"})
        problems = []
        r = script(ctx, "main-ahead-check.py", "--skill", "as-merge-deploy-test", "--cycle",
                   f"specs/{cyc}", cwd=root)
        expect(r, 1, "/as-synchronize-cycle input: @specs/cycle-03-x", "Javaslat",
               problems=problems, label="merge-deploy-test")
        r = script(ctx, "main-ahead-check.py", "--skill", "as-report-bug", "--cycle", f"specs/{cyc}", cwd=root)
        expect(r, 0, problems=problems, label="report-bug (felfüggesztett ciklus mellett)")
        return done(ctx, problems)
    return run


def _mac_undecided(ctx):
    root = project(ctx, conventions(arch="## Architektúra\n\nundecided\n\n"))
    problems = []
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-code-plan", cwd=root)
    expect(r, 1, "`Architektúra`", "/as-project-setup architecture", "javaslat",
           problems=problems, label="write-code-plan")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-tasks", cwd=root)
    expect(r, 0, problems=problems, label="write-tasks (az architektúra nem kell neki)")
    return done(ctx, problems)


def _mac_deploy_warning(ctx):
    root = project(ctx, conventions(dev="needed", trial="undecided"))
    problems = []
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    expect(r, 0, "⚠", "Deploy állapota: needed", "Próba-telepítés állapota: undecided",
           "/as-project-setup deploy", "Javaslat", problems=problems, label="write-spec")
    return done(ctx, problems)


# ── az `undecided` és a deploy-literálok olvasói ─────────────────────────────

def _phase_close_pr(ctx):
    root = project(ctx, conventions(pr="undecided"), cycle="cycle-01-x",
                   files={"specs/roadmap.md": "# Roadmap\n"})
    problems = []
    r = script(ctx, "phase-close.py", "--phase", "08", "--result", "pass", "--cycle",
               "specs/cycle-01-x", cwd=root)
    expect(r, 2, "PR submission", "/as-project-setup review-and-merge", "Javaslat",
           problems=problems, label="phase-close 08")
    return done(ctx, problems)


def _deploy_state_https(ctx):
    root = project(ctx, conventions(https="undecided"))
    problems = []
    r = script(ctx, "run-tests.py", "--deploy-state", "--conventions", "conventions.md", cwd=root)
    expect(r, 2, "HTTPS mindenhol", "/as-project-setup https", problems=problems, label="--deploy-state")
    r = script(ctx, "run-tests.py", "--deploy-state", "--allow-undecided", "--conventions",
               "conventions.md", cwd=root)
    expect(r, 0, "undecided", "/as-project-setup https", problems=problems,
           label="--deploy-state --allow-undecided")
    return done(ctx, problems)


def _deploy_state_contradiction(ctx):
    problems = []
    root = project(ctx, conventions(trial="ready", mode="—"))
    r = script(ctx, "run-tests.py", "--deploy-state", "--conventions", "conventions.md", cwd=root)
    expect(r, 2, "Próba-telepítés módja", "/as-project-setup deploy", problems=problems,
           label="ready mód nélkül")
    return done(ctx, problems)


def _sandbox_open(state):
    def run(ctx):
        cyc = "cycle-01-x"
        plan = "# Terv\n\n**Telepítést érint:** igen — új konfigurációs kulcs\n"
        root = project(ctx, conventions(trial=state, mode="`sandbox`" if state == "planned" else "—"), cycle=cyc, files={f"specs/{cyc}/plan.md": plan})
        problems = []
        r = script(ctx, "run-tests.py", f"specs/{cyc}/plan.md", "--sandbox", "--round-dir",
                   f"specs/{cyc}/test-report/validate/round-01", "--conventions", "conventions.md",
                   "--repo", ".", cwd=root)
        expect(r, 0, "/as-project-setup deploy", problems=problems, label=f"--sandbox ({state})")
        return done(ctx, problems)
    return run


def _ci_skip_undecided(ctx):
    """A CI-út: a `Skip PR validation if unchanged: undecided` nem csendes `no`."""
    from . import layout
    from .matrix import Combo
    root = project(ctx, conventions(pr="yes", skip="undecided"), remote=True,
                   branch="feature/cycle-01-x", files={"specs/roadmap.md": "# Roadmap\n"})
    (root / "specs" / "cycle-01-x").mkdir(parents=True, exist_ok=True)
    (root / "specs" / "cycle-01-x" / "plan.md").write_text("# Terv\n", encoding="utf-8")
    res = layout.install(Combo("claude", "hu", "hu"), root,
                         extra_args=["--sdd-mode", "centralized", "--ci-agent", "claude-code"])
    if res.returncode != 0:
        return Result("fail", f"a telepítés bukott (rc={res.returncode})")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "keret")
    git(root, "push", "-q", "origin", "feature/cycle-01-x")
    env = dict(os.environ, **GIT_ENV, AS_HEAD_REF="feature/cycle-01-x", AS_BASE_REF="main")
    r = ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), "--local", "--dry-run"],
                cwd=root, env=env, stdin_devnull=True, timeout=300)
    problems = []
    expect(r, 2, "Skip PR validation if unchanged", "/as-project-setup review-and-merge",
           problems=problems, label="ci-run-review-merge.sh --local --dry-run")
    return done(ctx, problems)


# ── git-preflight — a branch-nyitó fázisok munkafa-ellenőrzése ───────────────

def _gp(ctx, root, *args):
    r = script(ctx, "git-preflight.py", "--json", *args, cwd=root)
    try:
        return r, json.loads(r.stdout)
    except ValueError:
        return r, {}


def _gp_branches(ctx):
    problems = []
    root = project(ctx, conventions(), remote=True,
                   files={"specs/roadmap.md": "# Roadmap\n\n## Cycle 01 — x ✅\n\n## Cycle 02 — y\n"})
    r, d = _gp(ctx, root)
    if d.get("head") != "main" or d.get("next") != "branch" or d.get("main_fresh") is not True:
        problems.append(f"fő ág, friss: {d}")
    # a távoli előrébb jár → `pull`, és a script nem húz
    other = ctx.workdir / "other"
    subprocess.run(["git", "clone", "-q", str(ctx.workdir / "remote.git"), str(other)], check=True)
    (other / "uj.txt").write_text("x\n", encoding="utf-8")
    git(other, "add", "-A"); git(other, "commit", "-q", "-m", "elore"); git(other, "push", "-q", "origin", "main")
    head_before = git(root, "rev-parse", "HEAD").stdout.strip()
    r, d = _gp(ctx, root)
    if d.get("next") != "pull" or d.get("main_fresh") is not False or "git pull --ff-only" not in d.get("message", ""):
        problems.append(f"elavult fő ág: {d}")
    if git(root, "rev-parse", "HEAD").stdout.strip() != head_before:
        problems.append("a script húzott (a HEAD elmozdult)")
    git(root, "pull", "-q", "--ff-only", "origin", "main")
    # push-olatlan commit a fő ágon
    (root / "helyi.txt").write_text("x\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "helyi")
    r, d = _gp(ctx, root)
    if d.get("next") != "push-first" or d.get("unpushed") != 1:
        problems.append(f"push-olatlan commit: {d}")
    git(root, "push", "-q", "origin", "main")
    # piszkos fa
    (root / "piszkos.txt").write_text("x\n", encoding="utf-8")
    r, d = _gp(ctx, root)
    if d.get("next") != "dirty" or "piszkos.txt" not in d.get("dirty", []):
        problems.append(f"piszkos fa: {d}")
    (root / "piszkos.txt").unlink()
    # a saját ciklus ága (a roadmap nyitott ciklusa) és egy idegen ciklusé
    git(root, "switch", "-q", "-c", "feature/cycle-02-y")
    r, d = _gp(ctx, root)
    if d.get("head") != "own-cycle" or d.get("next") != "resume":
        problems.append(f"saját ciklus: {d}")
    r, d = _gp(ctx, root, "--cycle", "specs/cycle-03-z")
    if d.get("head") != "foreign-cycle" or d.get("next") != "foreign-cycle":
        problems.append(f"idegen ciklus: {d}")
    # linked worktree, leválasztott HEAD a friss origin/main-en
    git(root, "switch", "-q", "main")
    wt = ctx.workdir / "wt"
    git(root, "worktree", "add", "-q", "--detach", str(wt), "origin/main")
    r, d = _gp(ctx, wt)
    if d.get("worktree") != "linked" or d.get("head") != "detached" or d.get("next") != "branch":
        problems.append(f"linked worktree: {d}")
    return done(ctx, problems)


def _gp_no_vcs(ctx):
    root = project(ctx, conventions(vcs=False), vcs=False)
    r, d = _gp(ctx, root)
    problems = []
    if d.get("vcs") != "none" or d.get("next") != "no-vcs":
        problems.append(f"No-VCS: {d}")
    return done(ctx, problems)


# ── cycle-open — ciklusszám és ágnyitás ──────────────────────────────────────

def _co(ctx, root, *args):
    r = script(ctx, "cycle-open.py", *args, "--json", cwd=root)
    try:
        return r, json.loads(r.stdout)
    except ValueError:
        return r, {}


def _co_next_remote(ctx):
    """Két, csak a távolin foglalt szám mellett a helyes következő."""
    root = project(ctx, conventions(), remote=True, cycle="cycle-02-a",
                   files={"specs/roadmap.md": "# R\n\n## Cycle 03 — x\n"})
    for name in ("feature/cycle-05-tavoli", "feature/ABC-1-cycle-07-masik"):
        git(root, "push", "-q", "origin", f"main:refs/heads/{name}")
    r, d = _co(ctx, root, "--next")
    problems = []
    if r.returncode != 0 or d.get("next") != 8:
        problems.append(f"--next: rc={r.returncode} {d}")
    return done(ctx, problems)


def _co_create_forms(ctx):
    root = project(ctx, conventions(), files={"specs/roadmap.md": "# R\n"})
    problems = []
    for args, folder in ((["login"], "specs/cycle-01-login"),
                         (["fix", "--flow", "quick-flow"], "specs/cycle-02_quick-flow_fix"),
                         (["slug", "--bugfix-for", "01"], "specs/cycle-03_bugfix-for-01_slug"),
                         (["slug2", "--bugfix-for", "2", "--flow", "quick-flow"],
                          "specs/cycle-04_quick-flow_bugfix-for-02_slug2")):
        git(root, "switch", "-q", "main")
        r, d = _co(ctx, root, "--create", *args)
        want_branch = "feature/" + folder.split("/", 1)[1]
        if r.returncode != 0 or d.get("folder") != folder or d.get("branch") != want_branch:
            problems.append(f"--create {' '.join(args)}: rc={r.returncode} {d}")
        elif git(root, "branch", "--show-current").stdout.strip() != want_branch:
            problems.append(f"--create {' '.join(args)}: nem az új ágon áll")
    # folytatás: a saját ágon állva nincs ágváltás
    r, d = _co(ctx, root, "--create", "cycle-04_quick-flow_bugfix-for-02_slug2")
    if r.returncode != 0 or not d.get("resumed"):
        problems.append(f"folytatás: {d}")
    # meglévő mappához számítás nélkül ágat nyit
    git(root, "switch", "-q", "main")
    (root / "specs" / "cycle-09-kesz").mkdir(parents=True)
    r, d = _co(ctx, root, "--create", "cycle-09-kesz")
    if r.returncode != 0 or d.get("number") != 9 or d.get("branch") != "feature/cycle-09-kesz":
        problems.append(f"meglévő mappa: {d}")
    # rossz név
    r, d = _co(ctx, root, "--create", "Rossz_Nev")
    if r.returncode != 2:
        problems.append(f"nem kebab-case név: rc={r.returncode}")
    # 244 bájt fölött
    r, d = _co(ctx, root, "--create", "-".join(["hosszu"] * 40))
    if r.returncode != 2 or "244" not in d.get("error", ""):
        problems.append(f"túl hosszú ágnév: rc={r.returncode} {d}")
    return done(ctx, problems)


def _co_jira(ctx):
    conv = conventions().replace("`feature/cycle-NN-<name>`", "`feature/<jira>-cycle-NN-<name>`")
    root = project(ctx, conv)
    problems = []
    r, d = _co(ctx, root, "--create", "login")
    if r.returncode != 2 or "--jira" not in d.get("error", ""):
        problems.append(f"--jira nélkül: rc={r.returncode} {d}")
    r, d = _co(ctx, root, "--create", "login", "--jira", "ABC-12")
    if r.returncode != 0 or d.get("branch") != "feature/ABC-12-cycle-01-login":
        problems.append(f"--jira-val: rc={r.returncode} {d}")
    return done(ctx, problems)


def _co_not_template(ctx):
    conv = conventions().replace("`feature/cycle-NN-<name>`", "Jira-prefix és feature/ előtag")
    root = project(ctx, conv)
    r, d = _co(ctx, root, "--create", "login")
    problems = []
    if r.returncode != 2 or "/as-project-setup frissítés" not in d.get("error", ""):
        problems.append(f"nem sablon-alakú szabály: rc={r.returncode} {d}")
    return done(ctx, problems)


def _co_no_vcs(ctx):
    root = project(ctx, conventions(vcs=False), vcs=False, cycle="cycle-04-x")
    r, d = _co(ctx, root, "--create", "uj")
    problems = []
    if r.returncode != 0 or d.get("vcs") != "none" or d.get("folder") != "specs/cycle-05-uj" \
            or not (root / "specs" / "cycle-05-uj").is_dir():
        problems.append(f"No-VCS: rc={r.returncode} {d}")
    return done(ctx, problems)


# ── phase-commit — a fázis zárása egy hívásban ───────────────────────────────

def _pcm_repo(ctx, cyc="cycle-01-x"):
    root = project(ctx, conventions(), cycle=cyc,
                   files={"specs/roadmap.md": "# Roadmap\n\n## Cycle 01 — x\n",
                          f"specs/{cyc}/spec.md": "# Spec\n", "src/app.py": "x = 1\n"},
                   branch=f"feature/{cyc}")
    return root, f"specs/{cyc}"


def _pcm(ctx, root, *args):
    return script(ctx, "phase-commit.py", *args, cwd=root)


def _subject(root):
    return git(root, "log", "-1", "--format=%s").stdout.strip()


def _files(root):
    return set(git(root, "show", "--name-only", "--format=", "HEAD").stdout.split())


def _pcm_table(ctx):
    """A fázistábla sorai: a várt utak és a várt üzenet."""
    problems = []
    root, c = _pcm_repo(ctx)
    rows = [
        ("02", [], f"{c}/spec.md", "cycle-01: 02-spec", {f"{c}/spec.md"}),
        ("03a", [], f"{c}/plan.md", "cycle-01: 03a-code-plan", {f"{c}/plan.md"}),
        ("04", [], f"{c}/tasks.md", "cycle-01: 04-tasks", {f"{c}/tasks.md"}),
        ("05", [], f"{c}/analyze/analyze-report.md", "cycle-01: 05-analyze", {f"{c}/analyze/analyze-report.md"}),
        ("07", ["--add", "src/new.py"], "src/app.py", "cycle-01: 07-validate", {"src/app.py", "src/new.py"}),
        ("06", ["--message", "cycle-01: 06-implement - kész, validálásra kész"], f"{c}/tasks.md",
         "cycle-01: 06-implement - kész, validálásra kész", {f"{c}/tasks.md"}),
        ("manual-test-plan", [], f"{c}/manual-test-plan.md", "cycle-01: manual-test-plan",
         {f"{c}/manual-test-plan.md"}),
        ("01-repair", [], "specs/roadmap.md", "cycle-01: 01-cycles", {"specs/roadmap.md"}),
        ("08", ["--no-close"], "docs-generated/x.md", "cycle-01: 08-doc-sync",
         {"docs-generated/x.md", f"{c}/ale-spec.version"}),
    ]
    for phase, extra, touch, subject, must in rows:
        p = root / touch
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text((p.read_text(encoding="utf-8") if p.is_file() else "") + f"{phase}\n", encoding="utf-8")
        if phase == "07":
            (root / "src" / "new.py").write_text("y = 2\n", encoding="utf-8")
        r = _pcm(ctx, root, "--phase", phase, "--cycle", c, *extra)
        got = _files(root)
        if r.returncode != 0 or _subject(root) != subject or not must <= got:
            problems.append(f"{phase}: rc={r.returncode}, tárgy `{_subject(root)}`, fájlok {sorted(got)} — "
                            f"{(r.stdout + r.stderr).strip()[-200:]}")
    # a záró üzenet farka (a phase-close kimenete) a 04 sorában
    return done(ctx, problems)


def _pcm_outside(ctx):
    problems = []
    root, c = _pcm_repo(ctx)
    (root / c / "spec.md").write_text("# Spec\n\nmódosítva\n", encoding="utf-8")
    (root / "README.md").write_text("a felhasználó saját fájlja\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    if r.returncode != 1 or "--keep" not in (r.stdout + r.stderr) \
            or git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append(f"OUTSIDE: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c, "--keep", "README.md")
    if r.returncode != 0 or _subject(root) != "cycle-01: 02-spec" or "README.md" in _files(root):
        problems.append(f"--keep után: rc={r.returncode} tárgy `{_subject(root)}` — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


def _pcm_no_vcs(ctx):
    root = project(ctx, conventions(vcs=False), vcs=False, cycle="cycle-01-x",
                   files={"specs/roadmap.md": "# Roadmap\n"})
    r = _pcm(ctx, root, "--phase", "03b", "--cycle", "specs/cycle-01-x")
    problems = []
    if r.returncode != 0 or (root / ".git").exists():
        problems.append(f"No-VCS: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


def _pcm_missing_script(ctx):
    """Hiányzó keret-script → `exit 2`, nincs csendes kihagyás (a scriptek másolatán)."""
    import shutil
    base = ctx.workdir / "keret"
    tools = base / "scripts"
    shutil.copytree(SCRIPTS, tools, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(SCRIPTS.parent / "lang", base / "lang")
    (tools / "secrets-check.py").unlink()
    root, c = _pcm_repo(ctx)
    (root / c / "spec.md").write_text("# Spec\n\nx\n", encoding="utf-8")
    r = ctx.run([sys.executable, str(tools / "phase-commit.py"), "--phase", "02", "--cycle", c],
                cwd=root, env=dict(os.environ, **GIT_ENV), stdin_devnull=True, timeout=120)
    problems = []
    if r.returncode != 2 or "/as-version --verify" not in (r.stdout + r.stderr):
        problems.append(f"hiányzó secrets-check.py: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


def _pcm_quick_flow(ctx):
    cyc = "cycle-02_quick-flow_fix"
    root, c = _pcm_repo(ctx, cyc)
    (root / c / "spec-plan.md").write_text("# Spec-plan\n", encoding="utf-8")
    problems = []
    r = _pcm(ctx, root, "--phase", "quick-flow-1", "--cycle", c)
    if r.returncode != 2:
        problems.append(f"quick-flow --message nélkül: rc={r.returncode}")
    r = _pcm(ctx, root, "--phase", "quick-flow-1", "--cycle", c, "--message", "ABC-1: spec-plan jóváhagyva")
    if r.returncode != 0 or _subject(root) != "ABC-1: spec-plan jóváhagyva":
        problems.append(f"quick-flow-1: rc={r.returncode} tárgy `{_subject(root)}` — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


# ── secrets-check — a hibaanyag és az elemzés titok-literálja ───────────────

LEAK = "log: API_TOKEN=abcd1234efgh5678\n"


def _sx_paths(ctx):
    """`--paths` → a literál megállít (`fájl:sor`), paraméter nélkül figyelmeztetés marad."""
    bug = "specs/cycle-01-x/bugfix-01/bug-report.md"
    root = project(ctx, conventions(), files={bug: "# Hiba\n\n" + LEAK,
                                              ".alespec-issues/01-x.md": "# Elemzés\n\n" + LEAK})
    problems = []
    r = script(ctx, "secrets-check.py", "--paths", "specs/cycle-01-x/bugfix-01", cwd=root)
    expect(r, 1, f"{bug}:3", "API_TOKEN=***", problems=problems, label="--paths bugfix-01")
    r = script(ctx, "secrets-check.py", "--paths", ".alespec-issues", cwd=root)
    expect(r, 1, ".alespec-issues/01-x.md:3", problems=problems, label="--paths .alespec-issues")
    r = script(ctx, "secrets-check.py", cwd=root)
    expect(r, 0, ".alespec-issues/01-x.md:3", problems=problems, label="paraméter nélkül (figyelmeztetés)")
    if "abcd1234efgh5678" in (r.stdout + r.stderr):
        problems.append("a kimenet a titok értékét is kiírta")
    return done(ctx, problems)


def _pcm_bugfix_secret(ctx):
    """A `report-bug-fix` commitja megáll a hibaanyag titkán; az ok (stderr) a kimenetben."""
    root, c = _pcm_repo(ctx)
    (root / c / "bugfix-01").mkdir()
    (root / c / "bugfix-01" / "bug-report.md").write_text("# Hiba\n\n" + LEAK, encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    problems = []
    r = _pcm(ctx, root, "--phase", "report-bug-fix", "--cycle", c, "--bugfix", "01")
    expect(r, 1, f"{c}/bugfix-01/bug-report.md:3", "API_TOKEN=***", problems=problems, label="report-bug-fix titokkal")
    if git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append("titok mellett commit készült")
    (root / c / "bugfix-01" / "bug-report.md").write_text("# Hiba\n\nlog: API_TOKEN=***\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "report-bug-fix", "--cycle", c, "--bugfix", "01")
    if r.returncode != 0 or _subject(root) != "cycle-01: report-bug 01":
        problems.append(f"kitakarás után: rc={r.returncode} tárgy `{_subject(root)}` — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


# ── cycle-status — a hibajegyek eredménye az „Eredmény” részben ──────────────

JUNIT = ('<?xml version="1.0"?>\n<testsuite tests="3" failures="1" skipped="1">\n'
         '<testcase classname="tests.test_app" name="test_fixed"/>\n'
         '<testcase classname="tests.test_app" name="test_still_red"><failure>x</failure></testcase>\n'
         '<testcase classname="tests.test_app" name="test_skipped"><skipped/></testcase>\n</testsuite>\n')


def _cs_bug_results(ctx):
    """`igazolva` csak zöld reprodukáló teszttel; teszt nélkül, piros vagy kihagyott teszttel
    `nem igazolt`; a `Lezárva — nem hiba` hibajegy sorában `nem hiba`."""
    c = "specs/cycle-01-x"
    rd = f"{c}/test-report/validate/round-01"
    bug = "# Hibajegy {n} — x\n\n**Státusz:** {st}\n**Reprodukáló teszt neve:** {t}\n"
    files = {
        f"{c}/spec.md": "# Spec\n\n**Státusz:** Tervezésre kész\n",
        f"{c}/test-report/validate/validation-report.md": "# Validálás\n\n## Kör 01 — teljes kör — PASS\n\nrendben\n",
        f"{rd}/junit.xml": JUNIT,
        f"{rd}/results.json": json.dumps({"results": [{"kategoria": "unit", "eredmeny": f"{rd}/junit.xml"}]}),
        f"{c}/bugfix-01/bug-report.md": bug.format(n="01", st="Bedolgozva (cycle-01, 02)", t="tests.test_app > test_fixed"),
        f"{c}/bugfix-02/bug-report.md": bug.format(n="02", st="Bedolgozva (cycle-01, 02)", t="tests.test_app > test_still_red"),
        f"{c}/bugfix-03/bug-report.md": bug.format(n="03", st="Bedolgozva (cycle-01, 02)", t="—"),
        f"{c}/bugfix-04/bug-report.md": bug.format(n="04", st="Lezárva — nem hiba", t="—"),
        f"{c}/bugfix-05/bug-report.md": bug.format(n="05", st="Bedolgozva (cycle-01, 02)", t="tests.test_app > test_skipped"),
    }
    root = project(ctx, conventions(), files=files, branch="feature/cycle-01-x")
    r = script(ctx, "cycle-status.py", c, "--write", cwd=root)
    problems = []
    out = root / c / "cycle-status.md"
    text = out.read_text(encoding="utf-8") if out.is_file() else ""
    if r.returncode != 0 or not text:
        return done(ctx, [f"cycle-status --write: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}"])
    want = {"bugfix-01": "igazolva", "bugfix-02": "nem igazolt", "bugfix-03": "nem igazolt",
            "bugfix-04": "nem hiba", "bugfix-05": "nem igazolt"}
    for name, verdict in want.items():
        line = next((ln for ln in text.splitlines() if ln.startswith(f"- `{name}` — ")), "")
        if not line[len(f"- `{name}` — "):].startswith(verdict):
            problems.append(f"{name}: várt `{verdict}`, a sor: {line!r}")
    return done(ctx, problems)


# ── round-log — az LLM-szöveg fájlon át ──────────────────────────────────────

def _round_log_files(ctx):
    root = ctx.workdir / "proj"
    rep = "specs/cycle-01-x/test-report/validate/validation-report.md"
    (root / "specs/cycle-01-x/test-report/validate").mkdir(parents=True)
    tricky = 'a `$HOME` és "idézet" — `rm -rf $(x)`'
    (root / "f.json").write_text(json.dumps({"findings": [
        {"id": "VF-01", "severity": "Must fix", "what": tricky},
        {"id": "VF-02", "severity": "Suggested", "what": "apróság"}]}, ensure_ascii=False), encoding="utf-8")
    (root / "i.json").write_text(json.dumps({"items": [
        {"id": "VF-01", "what": "javítva: " + tricky, "files": ["src/a.py"], "cause": "OK: feltevés"}],
        "wontfix": [{"id": "VF-02", "reason": "nem éri meg — `x`"}]}, ensure_ascii=False), encoding="utf-8")
    (root / "scope.json").write_text(json.dumps({"changed": ["src/a.py"]}), encoding="utf-8")
    problems = []
    r = script(ctx, "round-log.py", "open", rep, "--type", "teljes", "--timestamp", "2026-10-12 10:00", cwd=root)
    expect(r, 0, problems=problems, label="open")
    r = script(ctx, "round-log.py", "close", rep, "--result", "FAIL", "--timestamp", "2026-10-12 10:05",
               "--findings-file", "f.json", cwd=root)
    expect(r, 0, problems=problems, label="close --findings-file")
    r = script(ctx, "round-log.py", "fix", rep, "--items-file", "i.json", "--fixer", "as-implement-fixer",
               "--verdict", "write-scope=CLEAN;contract=CLEAN", "--scope-json", "scope.json", cwd=root)
    expect(r, 0, problems=problems, label="fix --items-file")
    text = (root / rep).read_text(encoding="utf-8") if (root / rep).is_file() else ""
    for want in (tricky, "nem éri meg — `x`"):
        if want not in text:
            problems.append(f"a riportból hiányzik (vagy sérült): {want!r}")
    r = script(ctx, "round-log.py", "fix", rep, "--item", "VF-01|x|src/a.py", cwd=root)
    expect(r, 1, "--items-file", problems=problems, label="a régi --item")
    return done(ctx, problems)


# ── P9 — a telepített Python-előtag és a kódolás ─────────────────────────────

def _python_prefix(ctx):
    """A telepítő által kiválasztott parancs a telepített fában: csak az az előtag áll."""
    dest = ctx.workdir / "proj"
    dest.mkdir()
    r = ctx.run([sys.executable, str(SCRIPTS / "install-helper.py"), "claude", str(ROOT), str(dest),
                 "hu", "hu", "--sdd-mode", "isolated", "--python-cmd", "py -3"],
                cwd=ROOT, stdin_devnull=True, timeout=300)
    problems = []
    if r.returncode != 0:
        return Result("fail", f"a telepítés bukott (rc={r.returncode})")
    skills = dest / ".claude" / "skills"
    texts = [f.read_text(encoding="utf-8") for f in skills.rglob("*.md")]
    good = sum(t.count("py -3 .claude/scripts/") for t in texts)
    bad = sum(t.count("python3 .claude/scripts/") for t in texts)
    if good == 0 or bad != 0:
        problems.append(f"a telepített előtag: `py -3` {good}×, `python3` {bad}×")
    return done(ctx, problems)


PRODUCT_SCRIPTS = ("alespec-version", "cycle-status", "local-tls", "main-ahead-check", "roadmap-close",
                   "roadmap-merge", "secrets-check", "notify", "version-bump", "worktree-setup",
                   "write-scope-check", "cycle-open", "git-preflight", "phase-commit")


def _cp1252(ctx):
    """A termék-scriptek régi kódlapú konzolon (`cp1252`) sem buknak el a kiírásnál."""
    problems = []
    env = dict(os.environ, PYTHONIOENCODING="cp1252")
    for name in PRODUCT_SCRIPTS:
        r = ctx.run([sys.executable, str(SCRIPTS / f"{name}.py"), "--help"], cwd=ctx.workdir, env=env,
                    stdin_devnull=True, timeout=60)
        if "UnicodeEncodeError" in (r.stdout + r.stderr):
            problems.append(f"{name}.py --help: UnicodeEncodeError (cp1252)")
    return done(ctx, problems)


def _phase_close_not_a_bug(ctx):
    """A „nem hiba” hibajegy után a `report-bug` farka nem ajánl szinkronizálást; a
    `Rögzítve` hibajegy (lezárt spec mellett) igen."""
    c = "specs/cycle-01-x"
    spec = "# Spec\n\n**Státusz:** Tervezésre kész\n"
    root = project(ctx, conventions(), cycle="cycle-01-x", branch="feature/cycle-01-x",
                   files={f"{c}/spec.md": spec, "specs/roadmap.md": "# R\n"})
    bug = root / c / "bugfix-01" / "bug-report.md"
    bug.parent.mkdir(parents=True)
    problems = []
    for status, want_sync in (("Lezárva — nem hiba", False), ("Rögzítve", True)):
        bug.write_text(f"# Hibajegy 01 — x\n\n**Státusz:** {status}\n", encoding="utf-8")
        r = script(ctx, "phase-close.py", "--phase", "report-bug", "--result", "pass", "--cycle", c, cwd=root)
        has = "/as-synchronize-cycle" in (r.stdout or "")
        if r.returncode != 0 or has != want_sync:
            problems.append(f"{status}: rc={r.returncode}, szinkron-ajánlás={has} (várt {want_sync}) — "
                            f"{(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


def _phase_close_after_merge(ctx):
    """A `00` a commitja után közvetlenül beolvaszt: a záró farok a fázis commitját nevezi meg."""
    root = project(ctx, conventions(), branch="feature/project-setup", files={"specs/roadmap.md": "# R\n"})
    (root / "VERSION").write_text("0.1.0\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-01: 00-project-setup")
    sha = git(root, "rev-parse", "--short", "HEAD").stdout.strip()
    git(root, "switch", "-q", "main"); git(root, "merge", "-q", "--no-ff", "-m", "Merge feature/project-setup", "feature/project-setup")
    r = script(ctx, "phase-close.py", "--phase", "00", "--result", "pass", cwd=root)
    problems = []
    first = (r.stdout or "").splitlines()[:1]
    if r.returncode != 0 or not first or sha not in first[0]:
        problems.append(f"merge után a farok első sora: {first} (várt: {sha})")
    return done(ctx, problems)


CASES = [
    ("main-ahead-check/old-format-add-cycles", _mac_old_format("as-add-cycles")),
    ("main-ahead-check/old-format-merge", _mac_old_format("as-merge")),
    ("main-ahead-check/old-format-report-bug", _mac_old_format("as-report-bug")),
    ("main-ahead-check/old-format-ci", _mac_old_format("as-write-spec", env={"AS_CI_RUN": "1"})),
    ("main-ahead-check/suspended", _mac_suspended(True)),
    ("main-ahead-check/suspended-no-vcs", _mac_suspended(False)),
    ("main-ahead-check/undecided-required", _mac_undecided),
    ("main-ahead-check/write-spec-deploy-warning", _mac_deploy_warning),
    ("readers/phase-close-pr-submission", _phase_close_pr),
    ("phase-close/after-merge", _phase_close_after_merge),
    ("phase-close/report-bug-not-a-bug", _phase_close_not_a_bug),
    ("readers/deploy-state-https", _deploy_state_https),
    ("readers/deploy-state-trial-contradiction", _deploy_state_contradiction),
    ("readers/sandbox-needed", _sandbox_open("needed")),
    ("readers/sandbox-planned", _sandbox_open("planned")),
    ("readers/ci-skip-undecided", _ci_skip_undecided),
    ("git-preflight/branches", _gp_branches),
    ("git-preflight/no-vcs", _gp_no_vcs),
    ("cycle-open/next-remote", _co_next_remote),
    ("cycle-open/create-forms", _co_create_forms),
    ("cycle-open/jira", _co_jira),
    ("cycle-open/not-template", _co_not_template),
    ("cycle-open/no-vcs", _co_no_vcs),
    ("phase-commit/table", _pcm_table),
    ("phase-commit/outside-keep", _pcm_outside),
    ("phase-commit/no-vcs", _pcm_no_vcs),
    ("phase-commit/missing-script", _pcm_missing_script),
    ("phase-commit/quick-flow-message", _pcm_quick_flow),
    ("phase-commit/report-bug-secret", _pcm_bugfix_secret),
    ("secrets-check/paths", _sx_paths),
    ("round-log/items-file", _round_log_files),
    ("cycle-status/bug-results", _cs_bug_results),
    ("install/python-prefix", _python_prefix),
    ("encoding/cp1252", _cp1252),
]


# A `T0/completeness` ezek esetét kéri számon (a script neve = az eset első tagja).
REQUIRED_SCRIPT_CASES = ("main-ahead-check", "git-preflight", "cycle-open", "phase-commit", "round-log")


def cases():
    return [Case(id=f"T0/scripts/{name}", layer="T0", run=fn) for name, fn in CASES]
