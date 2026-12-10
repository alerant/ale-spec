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
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from .cases import Case, Result
from .config import ROOT

SCRIPTS = ROOT / "prompts" / "scripts"
GIT_ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@t"}

# ── a minta-`conventions.md` darabjai ────────────────────────────────────────

MARKER = "**Konvenciók formátuma:** 10\n\n"
GIT = "## Git és branching konvenciók\n\n- **Verziókezelő:** git\n- **Fő branch:** `main`\n" \
      "- **Branch-elnevezési stratégia (BD8):** `feature/cycle-NN-<name>`\n\n"
NO_VCS = "## Git és branching konvenciók\n\n- **Verziókezelő:** NINCS verziókezelő (se GIT, se más), " \
         "és nem is lesz.\n\n"
ARCH = "## Architektúra\n\nnincs előírás\n\n"
RM = ("## Review and merge\n\n- **PR submission:** {pr}\n- **SDD mode:** isolated\n"
      "- **Skip PR validation if unchanged:** {skip}\n\n")
DEPLOY = ("## Deploy a teszt-környezetre\n\n**Deploy állapota:** `{dev}`\n**Ciklusvégi dev-teszt:** {cdt}\n\n"
          "### Próba-telepítés\n\n"
          "**Próba-telepítés állapota:** `{trial}`\n"
          "**Próba-telepítés módja:** {mode}\n\n"
          "## Telepítést érintő változások\n\n| Fajta | Minta | Miért |\n|---|---|---|\n"
          "| `files` | `deploy/**` | a telepítő készlet |\n"
          "| `config` | `deploy-source` | telepítéskor beadott paraméter |\n\n"
          "**Dev deploy a validálásban:** {devval}\n**Dev deploy útvonala:** {route}\n\n")
TLS = "## HTTPS és tanúsítványok\n\n**HTTPS mindenhol:** {https}\n**Helyi tanúsítványok:** `local-tls.py`\n\n"
TESTS = ("## Teszt-futtatás\n\n**Teszt-kategóriák:** unit\n\n")
# A mai sablon többi nem-mag szakasza: a jelölővel bíró fájlból hiányzó szakasz el nem
# döntött, ezért a minta mindet hordozza (egy eset a `rest=""`-tel hagyja el őket).
REST = ("## Teszt-riportolás\n\nnincs előírás\n\n## Verziózás\n\n| Modul | Munkakönyvtár | Verzió-szinkron parancs |\n|---|---|---|\n| — | — | — |\n\n"
        "## Projekt referenciák\n\nnincs\n\n## Ale-spec hibajelentés\n\n**Cél:** helyben\n\n")


def conventions(marker=True, vcs=True, arch=ARCH, pr="no", skip="no", dev="not-needed — nincs",
                trial="not-needed — nincs", mode="—", https="nem — helyi", rest=REST, devval="`undecided`",
                route="—", cdt=None):
    # a `Ciklusvégi dev-teszt`: a `ready` mintákban `igen` (a régi viselkedés: a ciklusvég telepít), különben `nem`
    cdt = cdt or ("igen" if str(dev).startswith("ready") else "nem")
    return ("# Projekt konvenciók\n\n" + (MARKER if marker else "") + (GIT if vcs else NO_VCS) + arch
            + RM.format(pr=pr, skip=skip) + DEPLOY.format(dev=dev, trial=trial, mode=mode, devval=devval,
                                                          route=route, cdt=cdt)
            + TLS.format(https=https) + TESTS + rest)


def git(cwd, *args):
    if args and args[0] == "commit" and getattr(_TB, "on", False):
        _banner_before_commit(cwd, any(re.fullmatch(r"-[a-z]*a[a-z]*", a) for a in args[1:]))
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                          env=dict(os.environ, **GIT_ENV))


# A gyakorló figyelmeztetés a tesztek saját commitjaiban (`T0/scripts/training-banner/gates-*`): a
# szálhoz kötött kapcsoló alatt a `git commit` előtt a commitba kerülő hatókörbeli Markdown-fájlok
# elé kerül a blokk — ahogy egy gyakorló telepítésben a `phase-commit.py` teszi. A meglévő
# kapu-esetek így olyan projekten futnak, amelynek minden commitolt ciklus-fájlja a blokkal kezdődik.
import threading  # noqa: E402

_TB = threading.local()


def _banner_no_vcs(cwd):
    """Git nélküli próbaprojektben a hívás előtt minden hatókörbeli fájl a blokkal kezdődik."""
    sys.path.insert(0, str(SCRIPTS))
    try:
        import training_banner
    finally:
        sys.path.remove(str(SCRIPTS))
    block = training_banner.banner_block()
    for rel in training_banner.candidates(cwd, ["."]):
        path = Path(cwd) / rel
        text = path.read_text(encoding="utf-8")
        if not training_banner.has_banner(text):
            path.write_text(block + text, encoding="utf-8")
            _TB.count = getattr(_TB, "count", 0) + 1


def _banner_before_commit(cwd, all_tracked):
    sys.path.insert(0, str(SCRIPTS))
    try:
        import training_banner
    finally:
        sys.path.remove(str(SCRIPTS))
    run = lambda *a: subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True,  # noqa: E731
                                    env=dict(os.environ, **GIT_ENV)).stdout.split("\0")
    rels = set(run("diff", "--cached", "--name-only", "-z", "--diff-filter=AM"))
    if all_tracked:
        rels |= set(run("diff", "--name-only", "-z", "--diff-filter=AM"))
    block, done_ = training_banner.banner_block(), []
    for rel in sorted(r for r in rels if r and training_banner.in_scope(r)):
        path = Path(cwd) / rel
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            if not training_banner.has_banner(text):
                path.write_text(block + text, encoding="utf-8")
                done_.append(rel)
    _TB.count = getattr(_TB, "count", 0) + len(done_)
    if done_:
        subprocess.run(["git", "add", "--", *done_], cwd=cwd, capture_output=True, env=dict(os.environ, **GIT_ENV))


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


CI_ENV_KEYS = ("AS_CI_RUN", "CI", "GITHUB_ACTIONS", "TF_BUILD", "GITLAB_CI", "JENKINS_URL",
               "BUILDKITE", "CIRCLECI", "AS_SONAR_SCOPE", "AS_ENV_FROM_FILES")


def script(ctx, name, *args, cwd, env=None):
    if getattr(_TB, "on", False) and not (Path(cwd) / ".git").exists():
        _banner_no_vcs(cwd)
    full_env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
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



def _mac_cycle_prereq(ctx):
    """Az `/as-add-cycles` belépője a ciklusok előfeltételén: `undecided` architektúra és referenciák, az LLD
    mutatója nélküli referenciák (üres, helyőrző, „nincs”) és a hiányzó `specs/test-conventions.md` → `exit 1`, mindhárom tétel a pótlás parancsával és példával; a
    „még nincs megadva” nyilatkozat (`specs/test-conventions.md`) és a kitöltött szakaszok mellett `exit 0`;
    a TC8 kapu a nyilatkozatot kihagyja."""
    keys = _rs_keys()
    problems = []
    rest = REST.replace("## Projekt referenciák\n\nnincs\n", "## Projekt referenciák\n\n`undecided`\n")
    root = project(ctx, conventions(arch="## Architektúra\n\n`undecided`\n\n", rest=rest))
    r = script(ctx, "main-ahead-check.py", "--skill", "as-add-cycles", cwd=root)
    expect(r, 1, keys["mac_prereq_head"].split("(")[0], "/as-project-setup architecture",
           "/as-project-setup references", "/as-project-setup test-conventions", "docs/design/lld.md",
           problems=problems, label="mind a három hiányzik")
    (root / "conventions.md").write_text(conventions(), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-add-cycles", cwd=root)
    expect(r, 1, "/as-project-setup references", "LLD", "/as-project-setup test-conventions", problems=problems,
           label="referenciák „nincs” — az LLD hiányzik")
    lld = REST.replace("## Projekt referenciák\n\nnincs\n",
                       "## Projekt referenciák\n\n- **HLD (High Level Design):** nincs még — később\n"
                       "- **LLD (Low Level Design):** _(pl. docs/design/lld.md)_\n")
    (root / "conventions.md").write_text(conventions(rest=lld), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-add-cycles", cwd=root)
    expect(r, 1, "/as-project-setup references", problems=problems, label="az LLD sablon-helyőrző")
    lld = lld.replace("_(pl. docs/design/lld.md)_", "docs/design/lld.md")
    (root / "conventions.md").write_text(conventions(rest=lld), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-add-cycles", cwd=root)
    expect(r, 1, "/as-project-setup test-conventions", problems=problems, label="csak a teszt-konvenciók hiányoznak")
    if "/as-project-setup architecture" in (r.stdout or "") or "/as-project-setup references" in (r.stdout or ""):
        problems.append("a kitöltött architektúrát vagy LLD-t is hiányolja")
    (root / "specs").mkdir(exist_ok=True)
    (root / "specs" / "test-conventions.md").write_text(
        "# Teszt konvenciók\n\n**Állapot:** még nincs megadva — a tesztkörnyezet most épül\n", encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-add-cycles", cwd=root)
    expect(r, 0, problems=problems, label="nyilatkozattal")
    (root / "specs" / "test-conventions.md").unlink()
    r = script(ctx, "main-ahead-check.py", "--skill", "as-add-cycle-before-current", cwd=root)
    expect(r, 1, "/as-project-setup test-conventions", problems=problems, label="előrevett ciklus, teszt-konvenciók nélkül")
    r = script(ctx, "cycle-renumber.py", "--check-running", cwd=root)
    expect(r, 1, "/as-add-cycles", problems=problems, label="előrevett ciklus, futó ciklus nélkül")
    (root / "specs" / "test-conventions.md").write_text(
        "# Teszt konvenciók\n\n**Állapot:** még nincs megadva — a tesztkörnyezet most épül\n", encoding="utf-8")
    r = script(ctx, "tc8-gate-check.py", cwd=root)
    expect(r, 0, keys["tc8_overall_skipped"].split("{")[0][:20], problems=problems, label="TC8 a nyilatkozaton")
    return done(ctx, problems)


def _tc8_setup_marker(ctx):
    """TC8 4. check: a `00` által a beállításkor ellenőrzött `R01` recept `Utolsó futás: 00-project-setup`
    jelölője friss marker (nem `FAIL`); a jelölő nélküli (`—`) recept `FAIL`."""
    problems = []
    root = ctx.workdir / "tc8"
    (root / "specs").mkdir(parents=True)
    (root / "conventions.md").write_text("# K\n", encoding="utf-8")
    for marker, fail in (("00-project-setup", False), ("—", True)):
        (root / "specs" / "test-conventions.md").write_text(
            "# Teszt konvenciók\n\n## 0. Koordináták\n\n- x\n\n## 1. Recept-regiszter\n\n### R01 — indítás\n\n"
            f"- **Indítás:** `docker compose up -d`\n- **Utolsó futás:** {marker}\n\n"
            "## 2. Minden körben szükséges lokális tesztek\n\n**Kötelező riport (TR3):** unit\n\n"
            "## 3. Minden körben szükséges integrációs tesztek\n\n**Kötelező riport (TR3):** e2e\n", encoding="utf-8")
        r = script(ctx, "tc8-gate-check.py", cwd=root)
        has = "recept `R01`" in (r.stdout or "") and "FAIL" in (r.stdout or "").split("recept `R01`")[0][-30:]
        if has != fail:
            problems.append(f"{marker}: a marker-FAIL {has} (várt {fail}) — {(r.stdout or '')[-400:]}")
    return done(ctx, problems)


def _mac_old_format_sync(ctx):
    """A szinkron belépője régi formátumú (és hibás kötött értékű) `conventions.md` mellett nem áll
    meg: a fő ág frissített fájlját épp a szinkron hozza át; ugyanott az `as-analyze` (a következő
    fázis) a `/as-project-setup frissítés`-sel továbbra is megáll."""
    problems = []
    root = project(ctx, conventions(marker=False))
    r = script(ctx, "main-ahead-check.py", "--skill", "as-synchronize", cwd=root)
    expect(r, 0, problems=problems, label="szinkron, régi formátum")
    if "/as-project-setup" in (r.stdout or ""):
        problems.append(f"szinkron, régi formátum: frissítést kér — {(r.stdout or '').strip()[-240:]}")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-analyze", cwd=root)
    expect(r, 1, "/as-project-setup frissítés", problems=problems, label="as-analyze, régi formátum")
    bad = ctx.workdir / "bad"
    bad.mkdir()
    (bad / "conventions.md").write_text(bound_conventions(merge="merge commit, hogy látsszon"), encoding="utf-8")
    git(bad, "init", "-q", "-b", "main"); git(bad, "add", "-A"); git(bad, "commit", "-q", "-m", "init")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-synchronize", cwd=bad)
    expect(r, 0, problems=problems, label="szinkron, hibás kötött érték")
    return done(ctx, problems)

def _mac_format_2(ctx):
    """A `2`-es jelölő (a régi Sonar-mezők alakja) régi formátum: a belépő a `frissítés`-re küld."""
    root = project(ctx, set_marker(conventions(), 2))
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    problems = []
    expect(r, 1, "/as-project-setup frissítés", "`2`", problems=problems, label="jelölő 2")
    return done(ctx, problems)


def _mac_format_3(ctx):
    """A `3`-as jelölő (a kategória-oszlop nélküli riport-tábla alakja) régi formátum: a
    belépő a `frissítés`-re küld."""
    root = project(ctx, set_marker(conventions(), 3))
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    problems = []
    expect(r, 1, "/as-project-setup frissítés", "`3`", problems=problems, label="jelölő 3")
    return done(ctx, problems)


# ── conventions-check — a kötött értékű mezők ────────────────────────────────

MS = ("## Merge stratégia\n\n- **Szolgáltató:** {provider}\n- **Merge típusa:** {merge}\n"
      "_a ciklus ága a történetben is látsszon_\n\n")


def bound_conventions(merge="merge commit", provider="Lokális (nincs PR)", **kw):
    """A minta-`conventions.md` a `## Merge stratégia` szakasszal (a kötött mezők közül a
    `Szolgáltató` és a `Merge típusa`)."""
    return conventions(**kw) + MS.format(provider=provider, merge=merge)


def _cc_values(ctx):
    """`values`: a tiszta fájl `exit 0`; a farok `exit 1` a hellyel, a javaslattal és a
    paranccsal; az ismeretlen érték javaslat nélkül; a `Szolgáltató` mindkét nyelvi lokális
    értéke és a `Skip PR validation if unchanged: n/a` tiszta; az `SDD mode: n/a` hiba; a
    `HTTPS mindenhol` ismeretlen szava hiba, a `nem — <indok>` alakja nem; `conventions.md`
    nélkül `exit 2`."""
    problems = []
    root = project(ctx, bound_conventions(skip="n/a"))
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 0, "rendben",
           problems=problems, label="tiszta")
    for provider in ("Local (no PR)", "GitHub"):
        (root / "conventions.md").write_text(bound_conventions(provider=provider), encoding="utf-8")
        expect(script(ctx, "conventions-check.py", "values", cwd=root), 0, problems=problems,
               label=f"Szolgáltató: {provider}")
    (root / "conventions.md").write_text(
        bound_conventions(merge="merge commit, hogy a ciklus ága a történetben is látsszon"), encoding="utf-8")
    line = next(i for i, l in enumerate((root / "conventions.md").read_text().splitlines(), 1)
                if "Merge típusa" in l)
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 1, f"conventions.md:{line}",
           "Merge típusa", "csak `merge commit` kerüljön", "/as-project-setup review-and-merge",
           problems=problems, label="farok")
    (root / "conventions.md").write_text(bound_conventions(merge="fast-forward"), encoding="utf-8")
    r = script(ctx, "conventions-check.py", "values", cwd=root)
    expect(r, 1, "`fast-forward`", "válaszd az egyiket", problems=problems, label="ismeretlen")
    if "kerüljön" in (r.stdout or ""):
        problems.append("ismeretlen: javaslat nem állhat")
    sdd = bound_conventions().replace("**SDD mode:** isolated", "**SDD mode:** n/a")
    (root / "conventions.md").write_text(sdd, encoding="utf-8")
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 1, "SDD mode",
           problems=problems, label="SDD mode: n/a")
    (root / "conventions.md").write_text(bound_conventions(https="talán"), encoding="utf-8")
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 1, "HTTPS mindenhol", "/as-project-setup https",
           problems=problems, label="HTTPS ismeretlen")
    (root / "conventions.md").write_text(bound_conventions(https="nem — csak helyi próba"), encoding="utf-8")
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 0, problems=problems,
           label="HTTPS nem — indok")
    (root / "conventions.md").unlink()
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 2, "conventions.md",
           problems=problems, label="nincs fájl")
    return done(ctx, problems)


def _cc_json(ctx):
    """`values --json`: ugyanazok a tételek gépi alakban (mező, talált, megengedett, javaslat, parancs)."""
    problems = []
    root = project(ctx, bound_conventions(merge="merge commit (közvetlen)", https="talán"))
    r = script(ctx, "conventions-check.py", "values", "--json", cwd=root)
    expect(r, 1, problems=problems, label="json")
    try:
        data = json.loads(r.stdout)
        keys = sorted(e["key"] for e in data["errors"])
        if keys != ["https-everywhere", "merge-type"]:
            problems.append(f"json: a tételek {keys}")
        mt = next(e for e in data["errors"] if e["key"] == "merge-type")
        if mt["suggestion"] != "merge commit" or "squash" not in mt["allowed"] or \
                "review-and-merge" not in mt["command"]:
            problems.append(f"json: a merge-type tétele {mt}")
    except (ValueError, KeyError, StopIteration) as exc:
        problems.append(f"json: nem olvasható ({exc}) — {r.stdout[-200:]}")
    return done(ctx, problems)


def _cc_get(ctx):
    """`get merge-type`: tiszta értékre a normalizált érték (`exit 0`), farkosra `exit 1`;
    ismeretlen kulcsra `exit 2`."""
    problems = []
    root = project(ctx, bound_conventions(merge="`Merge Commit`"))
    r = script(ctx, "conventions-check.py", "get", "merge-type", cwd=root)
    expect(r, 0, problems=problems, label="get tiszta")
    if r.stdout.strip() != "merge commit":
        problems.append(f"get tiszta: a kimenet {r.stdout.strip()!r}")
    (root / "conventions.md").write_text(bound_conventions(merge="merge commit, hogy x"), encoding="utf-8")
    expect(script(ctx, "conventions-check.py", "get", "merge-type", cwd=root), 1, "merge commit",
           problems=problems, label="get farok")
    expect(script(ctx, "conventions-check.py", "get", "nincs-ilyen", cwd=root), 2, "merge-type",
           problems=problems, label="get ismeretlen kulcs")
    return done(ctx, problems)


def _mac_bad_value(ctx):
    """A belépő 1b. lépése: a hibás `Merge típusa` mellett a fázis `exit 1`-gyel áll meg (a
    `⛔` sor, a hely, a javaslat, a parancs); az `as-project-setup` és az `as-report-bug`
    átmegy; az `as-cycle-status` csak figyelmeztet; a `--format-only` `exit 1` a CI-szöveggel;
    tiszta fájlon mind `exit 0`."""
    problems = []
    root = project(ctx, bound_conventions(merge="merge commit, hogy a ciklus ága látsszon"))
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    expect(r, 1, "⛔", "Merge típusa", "csak `merge commit` kerüljön", "/as-project-setup review-and-merge",
           problems=problems, label="write-spec")
    for skill in ("as-project-setup", "as-report-bug"):
        r = script(ctx, "main-ahead-check.py", "--skill", skill, cwd=root)
        expect(r, 0, problems=problems, label=skill)
        if "Merge típusa" in (r.stdout or ""):
            problems.append(f"{skill}: a kötött mező hibáját kiírta")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-cycle-status", cwd=root)
    expect(r, 0, "⚠", "Merge típusa", problems=problems, label="cycle-status")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "a PR köre nem indul", "Merge típusa", "push a PR ágára", problems=problems, label="--format-only")
    if "a fázis itt megáll" in (r.stdout or ""):
        problems.append("--format-only: a helyi skillnek szóló szöveg")
    (root / "conventions.md").write_text(bound_conventions(), encoding="utf-8")
    git(root, "commit", "-q", "-am", "tiszta")
    for args in (("--skill", "as-write-spec"), ("--skill", "as-cycle-status"), ("--format-only",)):
        r = script(ctx, "main-ahead-check.py", *args, cwd=root)
        expect(r, 0, problems=problems, label="tiszta " + " ".join(args))
        if "Merge típusa" in (r.stdout or ""):
            problems.append(f"tiszta {args}: kötött-mező sor")
    return done(ctx, problems)


PLUGINS_ONLY = ("# Projekt konvenciók\n\n" + MARKER.strip() + "\n**Setup state:** plugins-only\n\n"
                "_The project setup is not finished: only the plugin instances and their own lines are here._\n\n"
                "## Projekt referenciák\n\n- **LLD (Low Level Design):** "
                "https://x.atlassian.net/wiki/spaces/A/pages/1/LLD\n")


def _mac_plugins_only(ctx):
    """E14 — a félkész `conventions.md` (`Setup state: plugins-only`): minden fázis `exit 1`-gyel áll meg a
    `/as-project-setup` paranccsal (a formátum- és a kötött-mező hibát nem írja ki), az `as-project-setup` és
    az `as-help` átmegy, az `as-cycle-status` csak figyelmeztet, a CI-belépő `--format-only`-ja `exit 1` a
    CI-szöveggel; a mező törlése után a fázis a mai módon fut tovább (itt: a ciklusok előfeltétele állít meg)."""
    problems = []
    root = project(ctx, PLUGINS_ONLY)
    for skill in ("as-add-cycles", "as-write-spec", "as-report-bug", "as-synchronize"):
        r = script(ctx, "main-ahead-check.py", "--skill", skill, cwd=root)
        expect(r, 1, "⛔", "Setup state: plugins-only", "/as-project-setup", problems=problems, label=skill)
        if "régi formátumú" in (r.stdout or "") or "Merge típusa" in (r.stdout or ""):
            problems.append(f"{skill}: a félkész fájlra formátum- vagy kötött-mező hibát írt")
    for skill in ("as-project-setup", "as-help"):
        r = script(ctx, "main-ahead-check.py", "--skill", skill, cwd=root)
        expect(r, 0, problems=problems, label=skill)
        if "plugins-only" in (r.stdout or ""):
            problems.append(f"{skill}: a kivételes skillnek is megállást írt")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-cycle-status", cwd=root)
    expect(r, 0, "⚠", "plugins-only", problems=problems, label="cycle-status")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "plugins-only", "a PR köre nem indul", problems=problems, label="--format-only")
    (root / "conventions.md").write_text(PLUGINS_ONLY.replace("**Setup state:** plugins-only\n", ""),
                                         encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-add-cycles", cwd=root)
    if "plugins-only" in (r.stdout or ""):
        problems.append("a mező törlése után is a félkész állapotot jelzi")
    # a félkész fájlt a `./alespec plugin` írja, a jelölő a `CONVENTIONS_FORMAT`-ból (nem a skill mintájából)
    # az első kérdés alatt a lépések: telepítés, az MCP-szerver, példányonként a `./alespec plugin setup`
    for lang, needles in (("en", ("./install-plugin.sh", "copilot mcp add --transport http", "./alespec plugin setup <code>",
                                 "(B) no — I continue the setup without a plugin")),
                          ("hu", ("./install-plugin.sh", "copilot mcp add --transport http", "./alespec plugin setup <kód>",
                                 "(B) nem — plugin nélkül folytatom a beállítást"))):
        text = (ROOT / "prompts" / f"skills-{lang}" / "00-project-setup.md").read_text(encoding="utf-8")
        head = text.split("**The second run" if lang == "en" else "**A második futás")[0]
        problems.extend(f"{lang}: az első kérdés alatt nincs ott: {n}" for n in needles if n not in head)
        if "/as-project-setup plugins" in text:
            problems.append(f"{lang}: a `00` még a megszűnt `plugins` ágra mutat")
    return done(ctx, problems)


def _ci_pre_values(ctx):
    """A `CE-PRE` formátum-próbája a kötött mezőket is méri: a hibás `Merge típusa` mellett a
    `--local --dry-run` `✗` sorral és `exit 2`-vel áll meg, az ágens előtt."""
    problems = []
    conv = _ce_conv("none — a felhasználó utasítása, 2026-10-14", "none") + MS.format(
        provider="GitHub", merge="merge commit, hogy a ciklus ága látsszon")
    root, path = _ce_setup(ctx, problems, "ce-values", conv, "none")
    r = _ce_run(ctx, root, path, "--local")
    expect(r, 2, "✗ a `conventions.md` 1 kötött mezőjének értéke nem megengedett", "Merge típusa",
           "/as-project-setup review-and-merge", "push a PR ágára", problems=problems, label="--local")
    return done(ctx, problems)


def _ci_no_merge(ctx):
    """A CI-belépő nem olvaszt be: a head SHA-n kint lévő zöld pipa mellett a CE9 `exit 0`-val
    zár a „beolvasztás a PR-en az emberé” sorral — a CI-ben (`CLEAN`) és a `--local` körben
    (`DIRTY` mellett is) —, a csonk naplójában nincs `pr merge`, a PR `OPEN` marad."""
    problems = []
    conv = _ce_conv("none — a felhasználó utasítása, 2026-10-14", "none") + MS.format(
        provider="GitHub", merge="merge commit")
    root, path = _ce_setup(ctx, problems, "ce8", conv, "none")
    stub = ROOT / "tests" / "tools"
    path = f"{stub}{os.pathsep}{path}"
    genv = dict(os.environ, **GIT_ENV, PATH=path)
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    for argv in (["pr", "create", "--base", "main", "--head", "feature/cycle-01-x", "--title", "t", "--body", "b"],
                 ["api", f"repos/{{owner}}/{{repo}}/statuses/{head}", "-f", "state=success",
                  "-f", "context=alespec/review-and-test-runner"]):
        r = subprocess.run([str(stub / "gh"), *argv], cwd=root, capture_output=True, text=True, env=genv)
        if r.returncode != 0:
            problems.append(f"a csonk előkészítése bukott: {argv[0]} — {r.stderr[-200:]}")
            return done(ctx, problems)
    state_file = Path(str(ctx.workdir / "ce8.git") + ".gh-stub.json")
    log_file = Path(str(ctx.workdir / "ce8.git") + ".gh-stub.log")

    def run(*args, **extra):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("SONAR_", "AS_", "GH_STUB"))}
        env.update(GIT_ENV, PATH=path, AS_HEAD_REF="feature/cycle-01-x", AS_BASE_REF="main",
                   AS_PROVIDER="github", GH_TOKEN="t0", ANTHROPIC_API_KEY="t0", AS_PR_ID="1", **extra)
        return ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), *args], cwd=root, env=env,
                       stdin_devnull=True, timeout=300)

    for label, args, extra in (("CI, CLEAN", (), {}), ("--local, DIRTY", ("--local",), {"GH_STUB_MERGE_STATE": "DIRTY"})):
        r = run(*args, **extra)
        expect(r, 0, "CE9", "a beolvasztás a PR-en az emberé", problems=problems, label=label)
        log = log_file.read_text() if log_file.exists() else ""
        if re.search(r"^pr merge\b", log, re.M):
            problems.append(f"{label}: `gh pr merge` a csonk naplójában — {log[-300:]}")
        st = json.loads(state_file.read_text())
        if not st["prs"] or any(pr.get("state") != "OPEN" for pr in st["prs"]):
            problems.append(f"{label}: a PR nem `OPEN` — {st['prs']}")
    return done(ctx, problems)


def _cis_resolve(ctx, root, head_ref):
    env = dict(os.environ, **GIT_ENV, AS_BASE_REF="main", AS_HEAD_REF=head_ref, AS_PROJECT_ROOT=str(root),
               AS_SCRIPTS_DIR=str(SCRIPTS))
    return ctx.run(["bash", str(ROOT / "prompts" / "ci" / "ci-run-skill.sh"), "--resolve-cycle"], cwd=root,
                   env=env, stdin_devnull=True, timeout=60)


def _cis_resolve_merged(ctx):
    """`--resolve-cycle` beolvadt PR-en: a ciklus-ág a cél-ágba olvasztva (a különbség üres) →
    `exit 0`, a ciklus mappája a kimeneten, a tájékoztató sor a stderr-en; ciklusmappa nélküli,
    nem beolvadt ág → `exit 2` a lehetséges okokkal; beolvadt, de szám nélküli ágnév → `exit 2`."""
    problems = []
    root = project(ctx, conventions(), remote=True, files={"specs/roadmap.md": "# Roadmap\n"})
    for branch, folder in (("feature/cycle-01-health", "specs/cycle-01-health"), ("feature/health", "specs/cycle-02-x")):
        git(root, "switch", "-q", "-c", branch, "main")
        (root / folder).mkdir(parents=True, exist_ok=True)
        (root / folder / "spec.md").write_text("# Spec\n", encoding="utf-8")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", f"{folder}: spec")
        git(root, "switch", "-q", "main")
        git(root, "merge", "-q", "--no-ff", "-m", f"merge {branch}", branch)
        git(root, "push", "-q", "origin", "main", branch)
    git(root, "switch", "-q", "feature/cycle-01-health")
    r = _cis_resolve(ctx, root, "feature/cycle-01-health")
    expect(r, 0, "specs/cycle-01-health", "beolvadt", problems=problems, label="beolvadt ciklus-ág")
    if (r.stdout or "").strip() != "specs/cycle-01-health":
        problems.append(f"beolvadt ciklus-ág: a stdout `{(r.stdout or '').strip()}`")
    git(root, "switch", "-q", "-c", "feature/docs", "main")
    (root / "README.md").write_text("doksi\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "doksi")
    r = _cis_resolve(ctx, root, "feature/docs")
    expect(r, 2, "Lehetséges okok", "AS_BASE_REF", problems=problems, label="ciklus nélküli ág")
    if "szűrőjének ki kellett volna" in (r.stderr or ""):
        problems.append("ciklus nélküli ág: a régi, a pipeline-t hibáztató mondat")
    git(root, "switch", "-q", "feature/health")
    r = _cis_resolve(ctx, root, "feature/health")
    expect(r, 2, "cycle-NN", "specs/cycle-NN-", problems=problems, label="beolvadt, szám nélküli ágnév")
    return done(ctx, problems)


def _cis_no_merge_skill(ctx):
    """A CI nem futtat beolvasztó skillt: a `command` ággal telepített `.ci/ci-run-skill.sh
    as-merge <ciklus>` és ciklus-út nélkül is `exit 2` a `cis_x00` sorral, a ciklus feloldása
    nélkül, és a csonk-ágens (a sablonja egy jelzőfájlt írna) nem fut; ellenpróba: az
    `as-create-pr` mellett a csonk-ágens lefut (a jelzőfájl létrejön). Az `as-create-pr` előtt a
    két create-pr pont példányainak előellenőrzése: hiányzó titoknál az ágens nem indul."""
    from . import layout
    from .matrix import Combo
    problems = []
    root = project(ctx, conventions(), cycle="cycle-01-x", files={"specs/cycle-01-x/plan.md": "# Terv\n"},
                   branch="feature/cycle-01-x")
    marker = ctx.workdir / "agent-ran"
    res = layout.install(Combo("claude", "hu", "hu"), root,
                         extra_args=["--sdd-mode", "centralized", "--ci-agent", "command",
                                     "--ci-agent-command", f"touch {marker} {{prompt}}"])
    if res.returncode != 0:
        problems.append(f"a telepítés bukott (rc={res.returncode}) — {(res.stdout + res.stderr)[-300:]}")
        return done(ctx, problems)
    env = {k: v for k, v in os.environ.items() if not k.startswith("AS_")}
    env.update(GIT_ENV, AS_BASE_REF="main", AS_HEAD_REF="feature/cycle-01-x")

    def run(*args):
        return ctx.run(["bash", str(root / ".ci" / "ci-run-skill.sh"), *args], cwd=root, env=env,
                       stdin_devnull=True, timeout=120)

    for label, args in (("as-merge <ciklus>", ("as-merge", "specs/cycle-01-x")), ("as-merge", ("as-merge",))):
        r = run(*args)
        expect(r, 2, "ismeretlen skill: 'as-merge'", "az ember olvasztja be", problems=problems, label=label)
        text = (r.stdout or "") + (r.stderr or "")
        if "feloldva" in text or "specs/cycle-*/" in text:
            problems.append(f"{label}: a ciklus feloldása lefutott — {text[-200:]}")
        if marker.exists():
            problems.append(f"{label}: a csonk-ágens lefutott")
    run("as-create-pr", "specs/cycle-01-x")
    if not marker.exists():
        problems.append("ellenpróba (as-create-pr): a csonk-ágens nem futott — a jelzőfájl nem jelez")
    # E10 — az `as-create-pr` előellenőrzése a két create-pr pontra, az ágens indítása ELŐTT: egy
    # hiányzó titok megállít (`exit 2`, a csonk-ágens nem fut); a review kör pontjai nem számítanak.
    marker.unlink()
    d = root / ".alespec-plugins" / "02-pr-hook"
    d.mkdir(parents=True)
    (d / "config.json").write_text(json.dumps({"plugin": "webhook", "enabled": True,
                                               "run": [{"point": "before_create_pr", "priority": 10}],
                                               "plugin_settings": {"format": "slack",
                                                                   "url_env": "TEAM_SLACK_02_WEBHOOK_URL"}}),
                                   encoding="utf-8")
    env["AS_PLUGIN_CODE_DIR"] = str(ROOT / "prompts" / "plugins")
    r = run("as-create-pr", "specs/cycle-01-x")
    expect(r, 2, "TEAM_SLACK_02_WEBHOOK_URL", "az ágens indítása előtt", problems=problems,
           label="as-create-pr: a before_create_pr példányának hiányzó titka")
    if marker.exists():
        problems.append("as-create-pr: a hiányzó titok mellett is elindult az ágens")
    env["TEAM_SLACK_02_WEBHOOK_URL"] = "https://hooks.example.invalid/t0"
    run("as-create-pr", "specs/cycle-01-x")
    if not marker.exists():
        problems.append("as-create-pr: a titokkal az ágens nem indult el")
    return done(ctx, problems)


def _pcm_ci_skip_ci(ctx):
    """`AS_CI_RUN=1` mellett a fázis-commit üzenete ` [skip ci]`-vel végződik (az önellenőrzés
    ezt az üzenetet veti össze), nélküle a régi üzenet áll."""
    problems = []
    root, c = _pcm_repo(ctx)
    for env, subject in (({"AS_CI_RUN": "1"}, "cycle-01: 07-validate [skip ci]"),
                         ({}, "cycle-01: 07-validate")):
        (root / "src" / "app.py").write_text(f"x = {len(env) + 2}\n", encoding="utf-8")
        r = _pcm(ctx, root, "--phase", "07", "--cycle", c, tools=_pcm_green_gate(ctx), env=env)
        if r.returncode != 0 or _subject(root) != subject:
            problems.append(f"{env or 'helyben'}: rc={r.returncode}, tárgy `{_subject(root)}` (várt `{subject}`) — "
                            f"{(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


PUSH_EVIDENCE_FUNCS = ("ui_text", "ci_git", "remote_head", "cycle_prefix", "push_evidence")


def _ci_push_skip_guard(ctx):
    """A CE6 védőhálója (`push_evidence`, a `prompts/ci/ci-run-review-merge.sh`-ból
    kivágva): a feltolandó, `[skip ci]` nélküli fej-commitra a push előtt egy üres
    `cycle-01: ci — [skip ci]` commit kerül, és ez lesz a távoli fej; ha a `HEAD` a távoli
    fej, nincs üres commit és nincs push; a `[skip ci]`-s fej változatlanul megy fel."""
    problems = []
    root = project(ctx, conventions(), cycle="cycle-01-x", files={"specs/cycle-01-x/plan.md": "# Terv\n"},
                   remote=True, branch="feature/cycle-01-x")
    git(root, "push", "-q", "origin", "feature/cycle-01-x")
    src = (ROOT / "prompts" / "ci" / "ci-run-review-merge.sh").read_text(encoding="utf-8")
    defs = []
    for name in PUSH_EVIDENCE_FUNCS:
        m = re.search(rf"^{name}\(\) \{{.*?^\}}$", src, re.M | re.S)
        if not m:
            problems.append(f"a `{name}` függvény nincs a CI-belépőben")
            return done(ctx, problems)
        defs.append(m.group(0))
    harness = ctx.workdir / "push-evidence.sh"
    harness.write_text("log() { printf '%s\\n' \"$*\"; }\nwarn() { printf '%s\\n' \"$*\" >&2; }\n"
                       + "\n".join(defs) + "\npush_evidence t0\n", encoding="utf-8")
    env = dict(os.environ, **GIT_ENV, CYCLE="specs/cycle-01-x", HEAD_REF="feature/cycle-01-x", FORK="0",
               CI_GIT_NAME="ci", CI_GIT_EMAIL="ci@t", SCRIPT_DIR=str(SCRIPTS), PYTHON_BIN=sys.executable)

    def run():
        return ctx.run(["bash", str(harness)], cwd=root, env=env, stdin_devnull=True, timeout=60)

    def remote():
        return git(root, "ls-remote", "origin", "refs/heads/feature/cycle-01-x").stdout.split()[0]

    git(root, "commit", "-q", "--allow-empty", "-m", "cycle-01: 07-validate")
    skill = git(root, "rev-parse", "HEAD").stdout.strip()
    r = run()
    expect(r, 0, "nem hordoz [skip ci]-t", problems=problems, label="[skip ci] nélküli fej")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    if remote() != head or head == skill:
        problems.append(f"[skip ci] nélküli fej: a távoli fej {remote()[:8]}, a HEAD {head[:8]}, a skill commitja {skill[:8]}")
    if _subject(root) != "cycle-01: ci — [skip ci]" or git(root, "rev-parse", "HEAD~1").stdout.strip() != skill:
        problems.append(f"[skip ci] nélküli fej: a tárgy `{_subject(root)}`, a szülő nem a skill commitja")
    r = run()
    expect(r, 0, problems=problems, label="HEAD = távoli fej")
    if git(root, "rev-parse", "HEAD").stdout.strip() != head or "[skip ci]" in (r.stdout or ""):
        problems.append("HEAD = távoli fej: új commit vagy védőháló-sor")
    git(root, "commit", "-q", "--allow-empty", "-m", "cycle-01: ci — validálás (zöld) [skip ci]")
    own = git(root, "rev-parse", "HEAD").stdout.strip()
    r = run()
    expect(r, 0, problems=problems, label="[skip ci]-s fej")
    if remote() != own or git(root, "rev-parse", "HEAD").stdout.strip() != own:
        problems.append("[skip ci]-s fej: a fej nem változatlanul ment fel")
    return done(ctx, problems)


def _rl_open_wrong_form(ctx):
    """`round-log.py open <ciklus> --folder pr-validate`: `exit 2`, a riport nem jön létre, a
    kimenetben a kimásolható helyes hívás (a riport útja, `--type full`, `--timestamp`); a
    hiányzó `--timestamp` ugyanígy; a helyes alak változatlanul működik."""
    problems = []
    root = project(ctx, conventions(), cycle="cycle-01-health")
    r = script(ctx, "round-log.py", "open", "specs/cycle-01-health", "--folder", "pr-validate", cwd=root)
    expect(r, 2, "open specs/cycle-01-health/test-report/pr-validate/validation-report.md --type full --timestamp",
           "date '+%Y-%m-%d %H:%M'", problems=problems, label="a ciklus mappája")
    if (root / "specs/cycle-01-health/test-report").exists():
        problems.append("a ciklus mappája: a rossz hívás írt")
    report = "specs/cycle-01-health/test-report/validate/validation-report.md"
    r = script(ctx, "round-log.py", "open", report, "--type", "full", cwd=root)
    expect(r, 2, f"open {report} --type full --timestamp", problems=problems, label="--timestamp nélkül")
    r = script(ctx, "round-log.py", "open", report, "--type", "full", "--timestamp", "2026-10-15 10:00", cwd=root)
    expect(r, 0, "round-subdir:", problems=problems, label="a helyes alak")
    return done(ctx, problems)


def _rt_phase_folder(ctx):
    """`run-tests.py <terv> --phase pr-validate`: `exit 2`, a kimenetben `--phase validate`; az
    ismeretlen szó a fázisok listájával; a helyes `--phase validate` nem ezen a hibán áll meg."""
    problems = []
    root = project(ctx, conventions(), cycle="cycle-01-x", files={"specs/cycle-01-x/plan.md": "# Terv\n"})
    r = script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--phase", "pr-validate", "--dry-run", cwd=root)
    expect(r, 2, "--phase validate", "nem a kör mappája", problems=problems, label="pr-validate")
    r = script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--phase", "valami", "--dry-run", cwd=root)
    expect(r, 2, "implement · validate · dev-test · all", problems=problems, label="ismeretlen")
    r = script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--phase", "validate", "--dry-run", cwd=root)
    if "nem a kör mappája" in (r.stdout or "") + (r.stderr or "") or "ismeretlen `--phase`" in (r.stderr or ""):
        problems.append("validate: a fázis-hiba szövege a helyes értékre")
    return done(ctx, problems)


def _install_ci_agent_effort(ctx):
    """A telepítő `ci_agent_config`-ja: érvénytelen effort (`claude` `ci_agent.effort: "huge"`)
    → `exit 1` a mező nevével; az `antigravity`-n tier-szó vagy effort → `exit 1`; a Cursor
    `auto` / `@inherit` modellje mellett effort → `exit 1`; érvényes értékeken a pár."""
    problems = []
    probe = (
        "import importlib.util, json, sys\n"
        "spec = importlib.util.spec_from_file_location('ih', sys.argv[1])\n"
        "ih = importlib.util.module_from_spec(spec); spec.loader.exec_module(ih)\n"
        "print(json.dumps(ih.ci_agent_config(json.loads(sys.argv[2]), sys.argv[3])))\n")
    cases = [
        ({"claude": {"ci_agent": {"model": "claude-sonnet-5-5", "effort": "huge"}}}, "claude-code", 1,
         "claude.ci_agent.effort"),
        ({"antigravity": {"ci_agent": {"model": "flash", "effort": None}}}, "antigravity", 1,
         "antigravity.ci_agent.model"),
        ({"antigravity": {"ci_agent": {"model": "gemini-3.8-flash-medium", "effort": "high"}}}, "antigravity", 1,
         "antigravity.ci_agent.effort"),
        ({"cursor": {"ci_agent": {"model": "auto", "effort": "high"}}}, "cursor", 1, "cursor.ci_agent.effort"),
        ({"copilot": {"ci_agent": {"model": "claude-haiku-5.5", "effort": "high"}}}, "copilot", 0,
         '["claude-haiku-5.5", "high"]'),
        ({"cursor": {"ci_agent": {"model": "@inherit", "effort": None}}}, "cursor", 0, '["", ""]'),
        ({}, "command", 0, '["", ""]'),
    ]
    for models, agent, code, needle in cases:
        r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS / "install-helper.py"), json.dumps(models), agent],
                    cwd=ctx.workdir, stdin_devnull=True, timeout=60)
        expect(r, code, needle, problems=problems, label=f"{agent} {models}")
    return done(ctx, problems)


def _av_format_line_lang(ctx):
    """Az `alespec-version.py` `format_line`-ja: `lang` nélkül a projekt nyelvén (a `hu`
    projektű infóra a mai magyar sor — ezt írja az `/as-version` és a stamp), `lang="en"`-nel
    angolul, ékezet nélkül (ezt írja a telepítő); git-es, `source: no-git` és `branch: null`
    infóra."""
    problems = []
    probe = (
        "import importlib.util, json, sys\n"
        "sys.path.insert(0, sys.argv[1])\n"
        "spec = importlib.util.spec_from_file_location('av', sys.argv[1] + '/alespec-version.py')\n"
        "av = importlib.util.module_from_spec(spec); spec.loader.exec_module(av)\n"
        "info = json.loads(sys.argv[2])\n"
        "print(json.dumps([av.format_line(info), av.format_line(info, lang='en')], ensure_ascii=False))\n")
    base = {"source": "https://example.invalid/ale-spec.git", "branch": "main", "commit": "0123456789abcdef",
            "dirty": False, "version": "v1.0.0", "snapshot": False, "installed_at": "2026-11-18T10:00:00Z",
            "platform": "claude", "prompt_lang": "hu", "project_lang": "hu"}
    tail_hu = "telepítve 2026-11-18, claude, prompt: hu, projekt: hu"
    tail_en = "installed 2026-11-18, claude, prompt: hu, project: hu"
    variants = [
        ("git", {}, "ale-spec v1.0.0 (main @ 0123456)", "ale-spec v1.0.0 (main @ 0123456)"),
        ("no-git", {"source": "no-git", "branch": None, "commit": None},
         "ale-spec v1.0.0 (ismeretlen forrás, git nélkül)", "ale-spec v1.0.0 (unknown source, without git)"),
        ("detached", {"branch": None},
         "ale-spec v1.0.0 (0123456, leválasztott HEAD)", "ale-spec v1.0.0 (0123456, detached HEAD)"),
    ]
    for label, patch, head_hu, head_en in variants:
        r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS), json.dumps(dict(base, **patch))],
                    cwd=ctx.workdir, stdin_devnull=True, timeout=60)
        if r.returncode != 0:
            problems.append(f"{label}: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
            continue
        got_hu, got_en = json.loads(r.stdout)
        if got_hu != f"{head_hu} — {tail_hu}":
            problems.append(f"{label}: a lang nélküli sor: {got_hu!r}")
        if got_en != f"{head_en} — {tail_en}":
            problems.append(f"{label}: a lang='en' sor: {got_en!r}")
        if re.search("[áéíóöőúüűÁÉÍÓÖŐÚÜŰ]", got_en):
            problems.append(f"{label}: ékezet a lang='en' sorban: {got_en!r}")
    return done(ctx, problems)


# ── cycle-open — a roadmap: elkezdett és tervezett ciklusok ───────────────────

def rm_block(num, title, done=False, pre="—", extra=""):
    return (f"## Cycle {num:02d} — {title}{' ✅' if done else ''}\n\n**Viselkedés:** {title}.\n\n"
            f"**Előfeltétel:** {pre}\n{extra}\n---\n\n")


def rm_text(*blocks, table=""):
    return "# Fejlesztési Roadmap\n\n**Státusz:** `Kész`\n\n" + table + "".join(blocks)


def rm_project(ctx, text, folders=(), vcs=True):
    files = {"specs/roadmap.md": text}
    for f in folders:
        files[f"specs/{f}/.keep"] = ""
    return project(ctx, conventions(vcs=vcs), vcs=vcs, files=files)


def rm_heads(root):
    return [l for l in (root / "specs" / "roadmap.md").read_text(encoding="utf-8").splitlines()
            if l.startswith("## Cycle")]


def _co_planned_behind(ctx):
    """A flowx-minta: lezárt `06`, tervezett `07` a lezárt `08` előtt → `--next` = `09`, a
    `planned_behind` a `07`-re; a `--create --dry-run` az új `09`-et és a `07 → 10`-et mondja, a
    beszúrás helye a tervezett címsora; a valódi `--create` után a sorrend `06`, `08`, `10`, és az
    új bejegyzés a helyére írva a `--check-roadmap` `exit 0`."""
    problems = []
    folders = [f"cycle-{n:02d}-c{n}" for n in range(1, 7)] + ["cycle-08_quick-flow_bugfix-for-05_x"]
    text = rm_text(rm_block(6, "Hat", True), rm_block(7, "SSE", pre="Cycle 04, Cycle 06"),
                   rm_block(8, "Javítás", True))
    root = rm_project(ctx, text, folders)
    r, d = _co(ctx, root, "--next")
    if r.returncode != 0 or d.get("next") != 9 or [x["num"] for x in d.get("planned_behind", [])] != [7]:
        problems.append(f"--next: rc={r.returncode} {d}")
    r, d = _co(ctx, root, "--create", "x", "--flow", "quick-flow", "--dry-run")
    if (r.returncode != 0 or d.get("number") != 9 or d.get("renumbered") != [
            {"from": 7, "to": 10, "title": "## Cycle 07 — SSE"}]
            or "Cycle 10 — SSE" not in (d.get("roadmap_insert_before") or "")):
        problems.append(f"--create --dry-run: rc={r.returncode} {d}")
    if "Cycle 07" not in (root / "specs/roadmap.md").read_text():
        problems.append("--dry-run: a roadmap változott")
    r, d = _co(ctx, root, "--create", "x", "--flow", "quick-flow")
    heads = rm_heads(root)
    if r.returncode != 0 or [h[9:11] for h in heads] != ["06", "08", "10"] or not d.get("roadmap_written"):
        problems.append(f"--create: rc={r.returncode} {heads} {d}")
    rm = root / "specs/roadmap.md"
    t = rm.read_text(encoding="utf-8")
    t = t.replace("## Cycle 10 — SSE", rm_block(9, "Új") + "## Cycle 10 — SSE")
    rm.write_text(t, encoding="utf-8")
    r = script(ctx, "cycle-open.py", "--check-roadmap", cwd=root)
    expect(r, 0, "rendben", problems=problems, label="--check-roadmap az új bejegyzéssel")
    return done(ctx, problems)


def _co_planned_refs(ctx):
    """Tisztán tervezett minta (lezárt `06`, tervezett `07`, `08`; a `08` `Előfeltétel: Cycle 07`,
    a `Kivezetési tételek` `cycle-07` cellája): az új ciklus `07`, a tervezettek `08`, `09`, a
    hivatkozások velük; `--planned 08` mellett a `08` címsora lesz `07`, a `07` → `08`, a blokkok a
    számuk sorrendjében, a `--check-roadmap` `exit 0`."""
    problems = []
    table = ("## Kivezetési tételek\n\n| TMP | Létrehozta | Kivezető ciklus |\n|---|---|---|\n"
             "| TMP-01 | cycle-06 | cycle-07 |\n\n")
    text = rm_text(rm_block(6, "Hat", True), rm_block(7, "Hét"), rm_block(8, "Nyolc", pre="Cycle 07"), table=table)
    root = rm_project(ctx, text, ["cycle-06-hat"])
    r, d = _co(ctx, root, "--create", "uj")
    t = (root / "specs/roadmap.md").read_text(encoding="utf-8")
    if r.returncode != 0 or d.get("number") != 7 or [h[9:11] for h in rm_heads(root)] != ["06", "08", "09"]:
        problems.append(f"--create: rc={r.returncode} {rm_heads(root)} {d}")
    if "**Előfeltétel:** Cycle 08" not in t or "| cycle-08 |" not in t or "Cycle 09 — Nyolc" not in t:
        problems.append(f"--create: a hivatkozások nem tolódtak — {t[-400:]}")
    root2 = ctx.workdir / "p2"
    root2.mkdir()
    shutil.copytree(root / "specs", root2 / "specs", ignore=shutil.ignore_patterns("cycle-07*"))
    (root2 / "specs/roadmap.md").write_text(text, encoding="utf-8")
    (root2 / "conventions.md").write_text(conventions(), encoding="utf-8")
    git(root2, "init", "-q", "-b", "main"); git(root2, "add", "-A"); git(root2, "commit", "-q", "-m", "i")
    r, d = _co(ctx, root2, "--create", "nyolc", "--planned", "08")
    t = (root2 / "specs/roadmap.md").read_text(encoding="utf-8")
    heads = rm_heads(root2)
    if (r.returncode != 0 or d.get("number") != 7 or heads[1] != "## Cycle 07 — Nyolc"
            or heads[2] != "## Cycle 08 — Hét" or "Cycle 07 — Nyolc" not in (d.get("roadmap_entry") or "")):
        problems.append(f"--planned 08: rc={r.returncode} {heads} {d}")
    if "**Előfeltétel:** Cycle 08" not in t:
        problems.append("--planned 08: az Előfeltétel nem a régi 07 új számára mutat")
    r = script(ctx, "cycle-open.py", "--check-roadmap", cwd=root2)
    expect(r, 0, problems=problems, label="--planned után --check-roadmap")
    r, d = _co(ctx, root2, "--create", "masik", "--planned", "05")
    if r.returncode != 2:
        problems.append(f"--planned nem tervezett számra: rc={r.returncode}")
    return done(ctx, problems)


def _co_check_renumber(ctx):
    """A roadmap invariánsa: lyuk a tervezettek között (`06` ✅, tervezett `08`, `09`) →
    `--check-roadmap` `exit 1` a `--renumber` paranccsal, a `--renumber` után `07`, `08` a
    hivatkozásokkal; a fájl-sorrend eltérése → `exit 1`, a `--renumber` után `exit 0`."""
    problems = []
    text = rm_text(rm_block(6, "Hat", True), rm_block(8, "Nyolc"), rm_block(9, "Kilenc", pre="Cycle 08"))
    root = rm_project(ctx, text, ["cycle-06-hat"])
    r = script(ctx, "cycle-open.py", "--check-roadmap", cwd=root)
    expect(r, 1, "--renumber", "nem folytatólagosak", problems=problems, label="lyuk")
    r = script(ctx, "cycle-open.py", "--renumber", "--dry-run", cwd=root)
    expect(r, 0, "`08` → `07`", problems=problems, label="--renumber --dry-run")
    if "Cycle 08 — Nyolc" not in (root / "specs/roadmap.md").read_text():
        problems.append("--renumber --dry-run: a roadmap változott")
    r = script(ctx, "cycle-open.py", "--renumber", cwd=root)
    t = (root / "specs/roadmap.md").read_text(encoding="utf-8")
    if r.returncode != 0 or [h[9:11] for h in rm_heads(root)] != ["06", "07", "08"] or \
            "**Előfeltétel:** Cycle 07" not in t:
        problems.append(f"--renumber: rc={r.returncode} {rm_heads(root)}")
    expect(script(ctx, "cycle-open.py", "--check-roadmap", cwd=root), 0, problems=problems, label="utána")
    (root / "specs/roadmap.md").write_text(
        rm_text(rm_block(6, "Hat", True), rm_block(8, "Nyolc"), rm_block(7, "Hét")), encoding="utf-8")
    expect(script(ctx, "cycle-open.py", "--check-roadmap", cwd=root), 1, "fájl-sorrend",
           problems=problems, label="sorrend")
    expect(script(ctx, "cycle-open.py", "--renumber", cwd=root), 0, problems=problems, label="sorrend --renumber")
    if [h[9:11] for h in rm_heads(root)] != ["06", "07", "08"]:
        problems.append(f"sorrend --renumber: {rm_heads(root)}")
    expect(script(ctx, "cycle-open.py", "--check-roadmap", cwd=root), 0, problems=problems, label="sorrend utána")
    return done(ctx, problems)


def _co_drop_planned(ctx):
    """`--drop-planned 07` (a `08` nem hivatkozik rá) → a `08` → `07`; rá mutató hivatkozásnál
    `exit 1` a hivatkozó sorral, a roadmap változatlan."""
    problems = []
    root = rm_project(ctx, rm_text(rm_block(6, "Hat", True), rm_block(7, "Hét"), rm_block(8, "Nyolc")),
                      ["cycle-06-hat"])
    r = script(ctx, "cycle-open.py", "--drop-planned", "07", cwd=root)
    if r.returncode != 0 or rm_heads(root) != ["## Cycle 06 — Hat ✅", "## Cycle 07 — Nyolc"]:
        problems.append(f"--drop-planned: rc={r.returncode} {rm_heads(root)}")
    text = rm_text(rm_block(6, "Hat", True), rm_block(7, "Hét"), rm_block(8, "Nyolc", pre="Cycle 07"))
    (root / "specs/roadmap.md").write_text(text, encoding="utf-8")
    r = script(ctx, "cycle-open.py", "--drop-planned", "07", cwd=root)
    expect(r, 1, "roadmap.md:", "Előfeltétel:** Cycle 07", problems=problems, label="hivatkozott")
    if (root / "specs/roadmap.md").read_text(encoding="utf-8") != text:
        problems.append("hivatkozott: a roadmap változott")
    return done(ctx, problems)


def _co_roadmap_errors(ctx):
    """Dupla szám: a `--next` `exit 0`, a `roadmap_errors` nem üres; a `--create` az új ciklus
    előtt `exit 1`-gyel megáll, ág nélkül. Lógó hivatkozás ugyanígy megállítja a `--create`-et."""
    problems = []
    root = rm_project(ctx, rm_text(rm_block(6, "Hat", True), rm_block(7, "Hét"), rm_block(7, "Másik")),
                      ["cycle-06-hat"])
    r, d = _co(ctx, root, "--next")
    if r.returncode != 0 or not d.get("roadmap_errors"):
        problems.append(f"dupla --next: rc={r.returncode} {d}")
    r = script(ctx, "cycle-open.py", "--create", "uj", cwd=root)
    expect(r, 1, "STOP", "dupla", problems=problems, label="dupla --create")
    if git(root, "branch", "--show-current").stdout.strip() != "main":
        problems.append("dupla --create: ágat nyitott")
    (root / "specs/roadmap.md").write_text(
        rm_text(rm_block(6, "Hat", True), rm_block(7, "Hét", pre="Cycle 12")), encoding="utf-8")
    r = script(ctx, "cycle-open.py", "--create", "uj", cwd=root)
    expect(r, 1, "Cycle 12", problems=problems, label="lógó hivatkozás --create")
    return done(ctx, problems)


def _co_history_and_running(ctx):
    """A flowx mai alakja (`06` ✅, `08` ✅, `09` elkezdve, a `07` lyuk) → `--check-roadmap`
    `exit 0`, a `07`-re egy tájékoztató sor. Futó ciklus ággal (`feature/cycle-07-x`, a
    roadmapban címsor jelölés nélkül) elkezdett: nem tolódik, a `--next` = `08`. No-VCS-ben a
    `--create` ugyanúgy átszámoz."""
    problems = []
    root = rm_project(ctx, rm_text(rm_block(6, "Hat", True), rm_block(8, "Nyolc", True), rm_block(9, "SSE")),
                      ["cycle-06-hat", "cycle-08-nyolc", "cycle-09-sse"])
    r = script(ctx, "cycle-open.py", "--check-roadmap", cwd=root)
    expect(r, 0, "történeti lyuk", "`07`", problems=problems, label="történeti lyuk")
    root2 = ctx.workdir / "p2"
    root2.mkdir()
    (root2 / "specs").mkdir()
    (root2 / "specs/roadmap.md").write_text(rm_text(rm_block(6, "Hat", True), rm_block(7, "Fut"), rm_block(8, "Terv")),
                                            encoding="utf-8")
    (root2 / "specs/cycle-06-hat").mkdir()
    (root2 / "conventions.md").write_text(conventions(), encoding="utf-8")
    git(root2, "init", "-q", "-b", "main"); git(root2, "add", "-A"); git(root2, "commit", "-q", "-m", "i")
    git(root2, "branch", "feature/cycle-07-fut")
    r, d = _co(ctx, root2, "--next")
    if r.returncode != 0 or d.get("next") != 8 or [x["num"] for x in d.get("planned", [])] != [8]:
        problems.append(f"futó ág --next: rc={r.returncode} {d}")
    r, d = _co(ctx, root2, "--create", "uj", "--dry-run")
    if r.returncode != 0 or d.get("number") != 8 or d.get("renumbered") != [
            {"from": 8, "to": 9, "title": "## Cycle 08 — Terv"}]:
        problems.append(f"futó ág --create: rc={r.returncode} {d}")
    root3 = ctx.workdir / "p3"
    (root3 / "specs/cycle-01-egy").mkdir(parents=True)
    (root3 / "specs/roadmap.md").write_text(rm_text(rm_block(1, "Egy", True), rm_block(2, "Kettő")), encoding="utf-8")
    (root3 / "conventions.md").write_text(conventions(vcs=False), encoding="utf-8")
    r, d = _co(ctx, root3, "--create", "uj")
    if r.returncode != 0 or d.get("vcs") != "none" or d.get("number") != 2 or \
            [h[9:11] for h in rm_heads(root3)] != ["01", "03"]:
        problems.append(f"No-VCS --create: rc={r.returncode} {rm_heads(root3)} {d}")
    return done(ctx, problems)


def ab_project(ctx, text, folders=(), cycle_branches=()):
    """Egy projekt a fő ágon a roadmappal, csupasz helyi `origin`-nel; a `cycle_branches`
    ágai a fő ágról nyílnak, egy commit-tal, és a távolira is felkerülnek."""
    root = rm_project(ctx, text, folders)
    bare = ctx.workdir / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    git(root, "remote", "add", "origin", str(bare))
    git(root, "push", "-q", "origin", "main")
    for b in cycle_branches:
        git(root, "switch", "-q", "-c", b)
        git(root, "commit", "-q", "--allow-empty", "-m", f"{b}: 01-cycles")
        git(root, "push", "-q", "origin", b)
        git(root, "switch", "-q", "main")
    return root


def _co_abandon_planned(ctx):
    """Tervezett `07`, `08`; a `07` elindult (ág, a távolin is), majd `--abandon 07` → a roadmap
    végén `## Törölt ciklusok` / `### SSE — DELETED` (dátum, ok, ág), a `08` → `07`, a helyi ág
    törölve, a távoli törlés parancsa kiírva; a távoli ág megvan, mégsem foglal számot (a
    `--next`, a `--check-roadmap`, a `--list-open` sem számolja); a törölt bejegyzés ágneve
    változatlan; a `cycle-status.py` az elvetett ciklus mappáját nem listázza."""
    problems = []
    text = rm_text(rm_block(6, "Hat", True), rm_block(7, "SSE", pre="Cycle 06"), rm_block(8, "Nyolc"))
    root = ab_project(ctx, text, ["cycle-06-hat"], ["feature/cycle-07-sse"])
    r, d = _co(ctx, root, "--abandon", "07", "--reason", "a téma elmaradt")
    t = (root / "specs/roadmap.md").read_text(encoding="utf-8")
    if r.returncode != 0 or d.get("local_deleted") != ["feature/cycle-07-sse"] or \
            d.get("remote_delete") != ["git push origin --delete feature/cycle-07-sse"]:
        problems.append(f"--abandon: rc={r.returncode} {d}")
    for needle in ("## Törölt ciklusok", "### SSE — DELETED", "**Ok:** a téma elmaradt", "`feature/cycle-07-sse`",
                   "## Cycle 07 — Nyolc"):
        if needle not in t:
            problems.append(f"a roadmapban nincs: {needle!r}")
    if "## Cycle 08" in t or "Cycle 07 — SSE" in t:
        problems.append("a régi címsor maradt")
    if "feature/cycle-07-sse" not in git(root, "branch", "-r").stdout:
        problems.append("a távoli ág eltűnt (a script nem törölhet távolit)")
    r, d = _co(ctx, root, "--next")
    if d.get("next") != 7:
        problems.append(f"--next a távoli elvetett ág mellett: {d.get('next')} (várt 07)")
    expect(script(ctx, "cycle-open.py", "--check-roadmap", cwd=root), 0, problems=problems, label="--check-roadmap")
    r, d = _co(ctx, root, "--list-open")
    if any("cycle-07-sse" in i["branch"] for i in d.get("open", [])):
        problems.append(f"--list-open: az elvetett ág nyitottnak látszik — {d}")
    (root / "specs/cycle-07-sse").mkdir()
    r = script(ctx, "cycle-status.py", cwd=root)
    if "cycle-07-sse" in (r.stdout or ""):
        problems.append("cycle-status: az elvetett ciklus a listában")
    return done(ctx, problems)


def _co_abandon_edges(ctx):
    """A fő ágon nyom nélküli ciklus → csak az ág törlése, roadmap-írás nincs; beolvasztott
    ciklusra `exit 2`; mögötte elkezdett ciklussal a szám történeti lyuk (tájékoztató sor)."""
    problems = []
    root = ab_project(ctx, rm_text(rm_block(6, "Hat", True)), ["cycle-06-hat"], ["feature/cycle-07-x"])
    before = (root / "specs/roadmap.md").read_text(encoding="utf-8")
    r, d = _co(ctx, root, "--abandon", "07", "--reason", "x")
    if r.returncode != 0 or d.get("roadmap_written") or d.get("local_deleted") != ["feature/cycle-07-x"]:
        problems.append(f"nyom nélkül: rc={r.returncode} {d}")
    if (root / "specs/roadmap.md").read_text(encoding="utf-8") != before:
        problems.append("nyom nélkül: a roadmap változott")
    r = script(ctx, "cycle-open.py", "--abandon", "06", "--reason", "x", cwd=root)
    expect(r, 2, "be van olvasztva", problems=problems, label="beolvasztott")
    text = rm_text(rm_block(6, "Hat", True), rm_block(7, "Hét"), rm_block(8, "Nyolc"))
    root2 = ctx.workdir / "p2"
    root2.mkdir()
    (root2 / "specs/cycle-06-hat").mkdir(parents=True)
    (root2 / "specs/cycle-06-hat/.keep").write_text("")
    (root2 / "specs/roadmap.md").write_text(text, encoding="utf-8")
    (root2 / "conventions.md").write_text(conventions(), encoding="utf-8")
    git(root2, "init", "-q", "-b", "main"); git(root2, "add", "-A"); git(root2, "commit", "-q", "-m", "i")
    git(root2, "branch", "feature/cycle-07-het")
    git(root2, "branch", "feature/cycle-08-nyolc")
    r, d = _co(ctx, root2, "--abandon", "07", "--reason", "x")
    if r.returncode != 0 or not any("`07`" in x for x in d.get("roadmap_info", [])):
        problems.append(f"történeti lyuk: rc={r.returncode} {d}")
    if "## Cycle 08 — Nyolc" not in (root2 / "specs/roadmap.md").read_text(encoding="utf-8"):
        problems.append("történeti lyuk: az elkezdett 08 elmozdult")
    return done(ctx, problems)


def _pcm_abandon(ctx):
    """`phase-commit.py --phase abandon` a fő ágon: rövid ág, a roadmap commitja, `--ff-only`
    vissza a fő ágra, az ág törölve, tiszta munkafa."""
    problems = []
    text = rm_text(rm_block(6, "Hat", True), rm_block(7, "SSE"), rm_block(8, "Nyolc"))
    root = ab_project(ctx, text, ["cycle-06-hat"], ["feature/cycle-07-sse"])
    _co(ctx, root, "--abandon", "07", "--reason", "x")
    r = script(ctx, "phase-commit.py", "--phase", "abandon", "--message", "chore: cycle-07 elvetve — x", cwd=root)
    expect(r, 0, "fast-forward", problems=problems, label="abandon")
    if git(root, "log", "-1", "--format=%s", "main").stdout.strip() != "chore: cycle-07 elvetve — x":
        problems.append("a fő ágon nincs az elvetés commitja")
    if "abandon-cycle-07" in git(root, "branch").stdout or git(root, "status", "--porcelain").stdout.strip():
        problems.append("az ág megmaradt, vagy a munkafa piszkos")
    if git(root, "branch", "--show-current").stdout.strip() != "main":
        problems.append("nem a fő ágon áll")
    return done(ctx, problems)


def _mac_pending_proposal(ctx):
    """Régi jelölőjű `conventions.md` és egy `.alespec-requests/conventions-pending.md` mellett a
    `--skill as-merge-deploy-test` `exit 1`, az üzenet első sora a függő javaslat (a dátummal és
    a `/as-project-setup frissítés` paranccsal); a fájl nélkül a mai szöveg; a `--format-only`
    CI-szövege a fájl mellett is változatlan."""
    problems = []
    pending = ("# Függő javaslat\n\n- **Dátum:** 2026-10-14 22:30\n- **Mód:** frissítés\n\n| T01 | … |\n\n"
               "**NEM ALKALMAZVA** — a jóváhagyásodig a `conventions.md` nem változik.\n")
    root = project(ctx, conventions(marker=False), files={".alespec-requests/conventions-pending.md": pending})
    r = script(ctx, "main-ahead-check.py", "--skill", "as-merge-deploy-test", cwd=root)
    first = ((r.stdout or "").strip().splitlines() or [""])[0]
    expect(r, 1, problems=problems, label="függő javaslattal")
    if "jóváhagyásra vár" not in first or "2026-10-14 22:30" not in first or "/as-project-setup frissítés" not in first:
        problems.append(f"az első sor nem a függő javaslat: {first!r}")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    if "jóváhagyásra vár" in (r.stdout or ""):
        problems.append("--format-only: a CI-szöveg a függő javaslatot is mondja")
    (root / ".alespec-requests/conventions-pending.md").unlink()
    r = script(ctx, "main-ahead-check.py", "--skill", "as-merge-deploy-test", cwd=root)
    expect(r, 1, "/as-project-setup frissítés", problems=problems, label="fájl nélkül")
    if "jóváhagyásra vár" in (r.stdout or ""):
        problems.append("fájl nélkül: a függő javaslat sora")
    return done(ctx, problems)


# ── report-gate-check — a riport-tábla a futtatási kategóriákhoz kötve ──────

RG_HEAD = ("## Teszt-riportolás\n\n**Riport-generálás kötelező:** igen\n**Artefaktum-útvonal alapja:** kör-mappa\n"
           "**Riport-fázisok:** validate, dev-test\n\n")
RG_TABLE = ("| Teszt-kategória | Futtatási kategóriák | Eszköz | Riport-generáló parancs | Artefaktum a kör-mappában |\n"
            "|---|---|---|---|---|\n"
            "| Unit | unit | pytest | `pytest --html=unit-report.html` | `unit-report.html` |\n"
            "| Lefedettség | unit | coverage.py | `coverage html` | `coverage/` |\n"
            "| Lefedettség (lcov) | unit | coverage.py | `coverage lcov` | `lcov.info` |\n"
            "| E2E | rest-e2e-remote | pytest | `pytest e2e --html=e2e-report.html` | `e2e-report.html` |\n\n")
RG_OLD_TABLE = ("| Teszt-kategória | Eszköz | Riport-generáló parancs | Artefaktum a kör-mappában |\n|---|---|---|---|\n"
                "| Unit | pytest | `pytest --html=unit-report.html` | `unit-report.html` |\n\n")
RG_CYCLE = "specs/cycle-01-x"


def _rg_project(ctx, table=RG_TABLE, marker=None):
    conv = conventions(rest=REST.replace("## Teszt-riportolás\n\nnincs előírás\n\n", RG_HEAD + table))
    root = project(ctx, set_marker(conv, marker) if marker else conv, vcs=False, cycle="cycle-01-x")
    return root


def _rg_round(root, folder, ran, files=None):
    """Egy kör mappája: `results.json` (a lefutott / `NOT_RUN` kategóriákkal, a kezdete egy perccel
    korábban) és a fájlok {út: tartalom}."""
    import time
    d = root / RG_CYCLE / "test-report" / folder
    d.mkdir(parents=True, exist_ok=True)
    (d / "results.json").write_text(json.dumps({"started_at": time.time() - 60, "results": [
        {"kategoria": k, "status": s} for k, s in ran.items()]}), encoding="utf-8")
    for rel, text in (files or {}).items():
        f = d / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
    return d


def _rg(ctx, root, folder):
    return script(ctx, "report-gate-check.py", "conventions.md", RG_CYCLE,
                  "--report-subdir", f"test-report/{folder}", cwd=root)


def _rg_remote_only(ctx):
    """A jelentés esete: a dev-tesztben csak egy távoli kategória futott — a unit- és a
    lefedettségi sor kihagyva, okkal, `exit 0` (régen: `exit 1`, a hiányzó unit-riporttal)."""
    root = _rg_project(ctx)
    _rg_round(root, "dev-test", {"rest-e2e-remote": "PASS", "unit": "NOT_RUN"},
              {"e2e-report.html": "<html>dev 1</html>"})
    r = _rg(ctx, root, "dev-test")
    problems = []
    expect(r, 0, "kihagyva", "unit", "e2e-report.html", problems=problems, label="csak távoli kategória")
    _rg_round(root, "validate/round-01", {"rest-e2e-remote": "NOT_RUN"})
    r = _rg(ctx, root, "validate/round-01")
    expect(r, 0, "egyik sor sem kötelező", problems=problems, label="nincs kötelező sor")
    return done(ctx, problems)


def _rg_missing_ran(ctx):
    """Egy lefutott kategória (`ENV` is lefutott) hiányzó artefaktuma `exit 1`, és a bukás
    szövege nem kér másolást."""
    root = _rg_project(ctx)
    _rg_round(root, "dev-test", {"rest-e2e-remote": "PASS", "unit": "ENV"},
              {"e2e-report.html": "<html>dev</html>", "coverage/index.html": "<html>c</html>",
               "lcov.info": "TN:\n"})
    r = _rg(ctx, root, "dev-test")
    problems = []
    expect(r, 1, "unit-report.html", "NE másold", problems=problems, label="hiányzó unit-riport")
    if "másold az artefaktumot" in (r.stdout or ""):
        problems.append("a bukás szövege másolást kér")
    return done(ctx, problems)


def _rg_copy(ctx):
    """`MÁSOLAT`: a `validate/round-02` egyfájlos HTML-riportja és HTML-es mappája bájtra azonos
    másolatként a `dev-test/`-ben → `exit 1`; az azonos, HTML nélküli `lcov.info` nem bukás; a
    vizsgált mappa saját köréből (`dev-test/round-03/`) a tetejére került azonos fájl sem."""
    root = _rg_project(ctx)
    same = {"unit-report.html": "<html>unit 2026-10-14 10:00</html>",
            "coverage/index.html": "<html>cov 10:00</html>", "coverage/app.js": "x()",
            "lcov.info": "TN:\nSF:a.py\nend_of_record\n"}
    _rg_round(root, "validate/round-02", {"unit": "PASS"}, same)
    _rg_round(root, "dev-test", {"unit": "PASS", "rest-e2e-remote": "NOT_RUN"}, same)
    r = _rg(ctx, root, "dev-test")
    problems = []
    expect(r, 1, "MÁSOLAT", "unit-report.html", "coverage/", problems=problems, label="kimásolt HTML-riport")
    if "lcov.info (MÁSOLAT)" in (r.stdout or ""):
        problems.append("az azonos, HTML nélküli `lcov.info` MÁSOLAT lett")
    own = {"unit-report.html": "<html>unit dev 11:00</html>", "coverage/index.html": "<html>cov 11:00</html>",
           "coverage/app.js": "x()", "lcov.info": "TN:\nSF:a.py\nend_of_record\n"}
    _rg_round(root, "dev-test", {"unit": "PASS", "rest-e2e-remote": "NOT_RUN"}, own)
    (root / RG_CYCLE / "test-report" / "dev-test" / "round-03").mkdir(parents=True, exist_ok=True)
    (root / RG_CYCLE / "test-report" / "dev-test" / "round-03" / "unit-report.html").write_text(
        own["unit-report.html"], encoding="utf-8")
    r = _rg(ctx, root, "dev-test")
    expect(r, 0, "lcov.info", problems=problems, label="saját riport, azonos lcov, saját kör")
    return done(ctx, problems)


def _rg_no_results(ctx):
    """`results.json` nélkül a futás bizonyítéka hiányzik → `exit 1`, a hiány okával."""
    root = _rg_project(ctx)
    d = root / RG_CYCLE / "test-report" / "dev-test"
    d.mkdir(parents=True)
    (d / "unit-report.html").write_text("<html>u</html>", encoding="utf-8")
    r = _rg(ctx, root, "dev-test")
    problems = []
    expect(r, 1, "results.json", "run-tests.py", problems=problems, label="results.json nélkül")
    return done(ctx, problems)


def _rg_old_table(ctx):
    """A régi, kategória-oszlop nélküli tábla `exit 2`, a `frissítés` paranccsal."""
    root = _rg_project(ctx, table=RG_OLD_TABLE, marker=3)
    _rg_round(root, "dev-test", {"unit": "PASS"}, {"unit-report.html": "<html>u</html>"})
    r = _rg(ctx, root, "dev-test")
    problems = []
    expect(r, 2, "Futtatási kategóriák", "/as-project-setup frissítés", problems=problems, label="régi tábla")
    return done(ctx, problems)


# ── pr-round fresh — a PR nélküli ciklusvég fő ág-ellenőrzése ────────────────

FR_CYCLE = "specs/cycle-01-x"
FR_REPORT = "# Validálási riport\n\n## Kör 1 — 2026-10-15 10:00 — teljes kör — PASS\n\nzöld\n"


def _fr_repo(ctx, quick=False, remote=False, doc_sync=True, plan="**Telepítést érint:** nem — könyvtár\n",
             trial="not-needed — nincs"):
    """A ciklus ága egy zöld validálási körrel (a kör commitja a `06` utolsó commitja), a `07`
    commitjával és — teljes flow-ban — a `08` commitjával (`docs-generated/`, `README.md`). A `trial` a
    projekt próba-telepítésének állapota (telepítést csak `ready` / `planned` / `needed` mellett kezel)."""
    files = {"src/a.py": "A = 1\n", "README.md": "# x\n"}
    root = project(ctx, conventions(trial=trial), cycle="cycle-01-x", files=files, remote=remote,
                   branch="feature/cycle-01-x")
    c = root / FR_CYCLE
    if not quick:
        (c / "plan.md").write_text("# Terv\n\n" + plan, encoding="utf-8")
    (root / "src" / "a.py").write_text("A = 2\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 06-implement - done")
    sha = git(root, "rev-parse", "HEAD").stdout.strip()
    v = c / "test-report" / "validate"
    (v / "round-01").mkdir(parents=True)
    (v / "validation-report.md").write_text(FR_REPORT, encoding="utf-8")
    (v / "round-01" / "results.json").write_text(json.dumps({"commit": sha, "dirty": False, "results": [
        {"kategoria": "unit", "status": "PASS"}]}), encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 07-validate")
    if not quick and doc_sync:
        (root / "docs-generated").mkdir()
        (root / "docs-generated" / "system-overview.md").write_text("# x\n", encoding="utf-8")
        (root / "README.md").write_text("# x — slugify\n", encoding="utf-8")
        (c / "doc-sync-plan.md").write_text("# terv\n", encoding="utf-8")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "cycle-01: 08-doc-sync")
    return root


def _fr(ctx, root):
    return script(ctx, "pr-round.py", "fresh", FR_CYCLE, cwd=root)


def _fr_commit(root, rel, text, msg, branch=None):
    if branch:
        git(root, "switch", "-q", branch)
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", msg)


def _fr_not_moved(ctx):
    """A fő ág nem mozdult; a `07` köre után csak a `08` írt (`README.md`, `docs-generated/`), utána
    csak a `specs/` változott → `exit 0`. Remote nélkül csak a helyi fő ág számít."""
    root = _fr_repo(ctx)
    problems = []
    expect(_fr(ctx, root), 0, "OK:", "main = ", problems=problems, label="nem mozdult")
    _fr_commit(root, "specs/roadmap.md", "# r\n", "cycle-01: roadmap")
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label="csak specs/ változott")
    return done(ctx, problems)


def _fr_sandbox_free(ctx):
    """Telepítést érintő ciklus `sandbox` sor nélkül: a `fresh` nem kéri a próba-telepítést → `exit 0`
    (a `skip` ugyanitt futtatná a PR körét)."""
    root = _fr_repo(ctx, plan="**Telepítést érint:** igen — a deploy/ változik\n"
                              "**Telepítés kipróbálása a validálásban:** igen — kipróbáljuk\n", trial="needed")
    problems = []
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label="sandbox nélkül")
    r = script(ctx, "pr-round.py", "skip", FR_CYCLE, "--base", "main", cwd=root)
    expect(r, 1, "RUN:", problems=problems, label="a skip ugyanitt")
    return done(ctx, problems)


def _fr_code_after(ctx):
    """A `08` lezárása után kódváltozás → `exit 1`, a validálás parancsával; a `08` commitjával
    bekerült kódfájl (a `08` fájljain kívül) → `exit 1`."""
    root = _fr_repo(ctx)
    _fr_commit(root, "src/a.py", "A = 3\n", "kézi javítás")
    problems = []
    r = _fr(ctx, root)
    expect(r, 1, "STOP:", "/as-validate input: @specs/cycle-01-x", "/as-doc-sync input: @specs/cycle-01-x",
           "/as-merge-deploy-test input: @specs/cycle-01-x", "ujjlenyomat nélkül készült", "kód változott",
           "egyszer újra kell validálni", "számol ujjlenyomatot", problems=problems, label="kód a 08 után")
    if "/as-synchronize" in r.stdout:
        problems.append("kód a 08 után: a kimenet a szinkront is kéri")
    shutil.rmtree(root)
    root = _fr_repo(ctx, doc_sync=False)
    (root / "docs-generated").mkdir()
    (root / "docs-generated" / "x.md").write_text("# x\n", encoding="utf-8")
    _fr_commit(root, "src/b.py", "B = 1\n", "cycle-01: 08-doc-sync")
    expect(_fr(ctx, root), 1, "src/b.py", "/as-validate input:", "a doc-sync saját fájljain kívül",
           "ujjlenyomat nélkül készült", "nem igazolhatók", "számol ujjlenyomatot",
           problems=problems, label="kód a 08 commitjában")
    return done(ctx, problems)


def _fr_main_ahead(ctx):
    """A fő ág előrement, nincs behozva → `exit 1` a szinkron, a validálás és a doc-sync parancsával;
    behozva (merge), de nincs utána zöld kör → `exit 1` a validálás parancsával, szinkron nélkül;
    a szinkron rebase-e után (a kör commitja nincs az ágon) → `exit 1` a validálás parancsával."""
    root = _fr_repo(ctx)
    _fr_commit(root, "src/m.py", "M = 1\n", "más ciklus", branch="main")
    git(root, "switch", "-q", "feature/cycle-01-x")
    problems = []
    expect(_fr(ctx, root), 1, "/as-synchronize input: @specs/cycle-01-x", "/as-validate input:",
           "/as-doc-sync input:", problems=problems, label="előrement, nincs behozva")
    git(root, "branch", "-q", "rebased")
    git(root, "merge", "-q", "--no-edit", "main")
    r = _fr(ctx, root)
    expect(r, 1, "/as-validate input: @specs/cycle-01-x", "main", problems=problems, label="behozva, nincs új kör")
    if "/as-synchronize" in r.stdout:
        problems.append("behozva: a kimenet a szinkront kéri")
    git(root, "switch", "-q", "rebased")
    git(root, "rebase", "-q", "main")
    r = _fr(ctx, root)
    expect(r, 1, "/as-validate input:", problems=problems, label="rebase után")
    if "/as-synchronize" in r.stdout:
        problems.append("rebase után: a kimenet a szinkront kéri")
    return done(ctx, problems)


def _fr_local_ahead(ctx):
    """A helyi fő ág egy commit-tal előrébb jár az `origin`-nál (egy másik ciklus PR nélkül
    beolvadt, nincs push-olva); a kör commitja csak az `origin` csúcsát tartalmazza → `exit 1` a
    szinkron parancsával. Push után, a helyi fő ág behozása nélkül is ugyanez."""
    root = _fr_repo(ctx, remote=True)
    problems = []
    expect(_fr(ctx, root), 0, "origin/main = ", problems=problems, label="remote, nem mozdult")
    _fr_commit(root, "src/m.py", "M = 1\n", "más ciklus", branch="main")
    git(root, "switch", "-q", "feature/cycle-01-x")
    expect(_fr(ctx, root), 1, "/as-synchronize", "main", problems=problems, label="a helyi fő ág előrébb")
    return done(ctx, problems)


def _fr_fetch_failed(ctx):
    """Elérhetetlen `origin`: a `fresh` `exit 2`, a fetch hibájának okával — nincs csendes
    visszaesés a helyi fő ágra."""
    root = _fr_repo(ctx)
    git(root, "remote", "add", "origin", str(ctx.workdir / "nincs-ilyen.git"))
    problems = []
    expect(_fr(ctx, root), 2, "git fetch origin main", problems=problems, label="elérhetetlen origin")
    return done(ctx, problems)


def _fr_quick_flow(ctx):
    """Quick-flow ciklus (nincs `plan.md`, nincs `08`): a kör commitjától mér; kódváltozásnál a
    `/as-validate-quick-flow` parancs, doc-sync nélkül."""
    root = _fr_repo(ctx, quick=True)
    problems = []
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label="quick-flow, nem mozdult")
    _fr_commit(root, "src/a.py", "A = 9\n", "kézi javítás")
    r = _fr(ctx, root)
    expect(r, 1, "/as-validate-quick-flow input: @specs/cycle-01-x", problems=problems, label="quick-flow, kód")
    if "/as-doc-sync" in r.stdout:
        problems.append("quick-flow: a kimenet a doc-syncet kéri")
    return done(ctx, problems)


def _fr_skip_framework_files(ctx):
    """A zöld kör után csak a keret fájljai változnak — egy újratelepítés (`.ci/x.sh` a
    nyilvántartással, egy `.alespec-env/` fájl) és egy `conventions.md`-sor → a `skip` és a `fresh`
    `exit 0`; egy forrásfájl változása → `exit 1`."""
    root = _fr_repo(ctx, doc_sync=False)
    problems = []
    skip = lambda: script(ctx, "pr-round.py", "skip", FR_CYCLE, "--base", "main", cwd=root)  # noqa: E731
    expect(skip(), 0, "SKIP:", problems=problems, label="a zöld kör után")
    (root / ".claude").mkdir(exist_ok=True)
    (root / ".claude" / "alespec-install.json").write_text(
        json.dumps({"schema": 2, "files": {".ci/x.sh": "0" * 64}}), encoding="utf-8")
    (root / ".alespec-env").mkdir(exist_ok=True)
    (root / ".alespec-env" / "deploy.env").write_text("X=1\n", encoding="utf-8")
    _fr_commit(root, ".ci/x.sh", "echo 1\n", "újratelepítés")
    _fr_commit(root, "conventions.md", conventions() + "\n<!-- egy sor -->\n", "conventions")
    expect(skip(), 0, "SKIP:", problems=problems, label="csak keretfájl és conventions.md")
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label="fresh: csak keretfájl és conventions.md")
    _fr_commit(root, "src/a.py", "A = 5\n", "kézi javítás")
    expect(skip(), 1, "RUN:", problems=problems, label="forrásfájl változott")
    return done(ctx, problems)

# ── a javító hurok utáni zöld kör a ciklusvégen (a kód ujjlenyomata) ─────────

def _ff_module():
    sys.path.insert(0, str(SCRIPTS))
    try:
        import framework_files
    finally:
        sys.path.pop(0)
    return framework_files


def _fl_repo(ctx, commit_fix=True):
    """A ciklus ága: a `06` commitja, utána a javító hurok commitolatlan javításai — egy módosított
    forrásfájl, egy új (nem követett) forrásfájl, egy törölt követett fájl, a `tasks.md` jelölője —,
    ezeken egy zöld teljes kör (`dirty: true`, a kód ujjlenyomatával, a `run-tests.py` közös
    számításával), majd a `07` commitja (`commit_fix=False`: a javítás nélkül, csak a ciklus mappája)."""
    files = {"src/a.py": "A = 1\n", "src/old.py": "O = 1\n", "README.md": "# x\n"}
    root = project(ctx, conventions(), cycle="cycle-01-x", files=files, branch="feature/cycle-01-x")
    c = root / FR_CYCLE
    (c / "plan.md").write_text("# Terv\n\n**Telepítést érint:** nem — könyvtár\n", encoding="utf-8")
    (c / "tasks.md").write_text("- [x] T1\n", encoding="utf-8")
    (root / "src" / "a.py").write_text("A = 2\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 06-implement - done")
    sha = git(root, "rev-parse", "HEAD").stdout.strip()
    (root / "src" / "a.py").write_text("A = 3  # javítva\n", encoding="utf-8")
    (root / "src" / "new.py").write_text("N = 1\n", encoding="utf-8")
    (root / "src" / "old.py").unlink()
    (c / "tasks.md").write_text("- [x] T1\n- [x] [validate-loop] F1\n", encoding="utf-8")
    fp, tree = _ff_module().worktree_fingerprint(root, revs=("HEAD",))
    v = c / "test-report" / "validate"
    (v / "round-01").mkdir(parents=True)
    (v / "validation-report.md").write_text(FR_REPORT, encoding="utf-8")
    (v / "round-01" / "results.json").write_text(json.dumps({
        "commit": sha, "dirty": True, "code_fingerprint": fp, "code_tree": tree,
        "results": [{"kategoria": "unit", "status": "PASS"}]}), encoding="utf-8")
    if commit_fix:
        git(root, "add", "-A")
    else:
        git(root, "add", "--", FR_CYCLE)
    git(root, "commit", "-q", "-m", "cycle-01: 07-validate")
    return root


def _fl_doc_sync(root, extra=None):
    (root / "docs-generated").mkdir(exist_ok=True)
    (root / "docs-generated" / "system-overview.md").write_text("# x\n", encoding="utf-8")
    (root / "README.md").write_text("# x — slugify\n", encoding="utf-8")
    (root / FR_CYCLE / "doc-sync-plan.md").write_text("# terv\n", encoding="utf-8")
    for rel, text in (extra or {}).items():
        (root / rel).write_text(text, encoding="utf-8")
    git(root, "add", "--", "docs-generated", "README.md", FR_CYCLE, *(extra or {}))
    git(root, "commit", "-q", "-m", "cycle-01: 08-doc-sync")


def _fl_fresh(ctx):
    """A javító hurok utáni, `dirty: true` zöld kör: a `07` (a javítással, az új fájllal, a törléssel) és
    a `08` (`README.md`, `docs-generated/`) commitja után a `fresh` `exit 0`; utána egy kézi
    kódváltozás → `exit 1`, a fájl nevével; a `07` commitja a javítás nélkül → `exit 1`; a `08` egy
    forrásfájlt is ír → `exit 1`; ujjlenyomat nélküli, `dirty: true` kör → `exit 1` (a mai szabály)."""
    problems = []
    root = _fl_repo(ctx)
    _fl_doc_sync(root)
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label="a 07 + 08 után")
    _fr_commit(root, "src/a.py", "A = 4\n", "kézi javítás")
    expect(_fr(ctx, root), 1, "STOP:", "src/a.py", "/as-validate input: @specs/cycle-01-x",
           problems=problems, label="kézi kódváltozás a 08 után")
    shutil.rmtree(root)
    root = _fl_repo(ctx, commit_fix=False)
    _fl_doc_sync(root)
    expect(_fr(ctx, root), 1, "STOP:", "src/a.py", problems=problems, label="a javítás nincs a 07 commitjában")
    shutil.rmtree(root)
    root = _fl_repo(ctx)
    _fl_doc_sync(root, extra={"src/b.py": "B = 1\n"})
    expect(_fr(ctx, root), 1, "src/b.py", problems=problems, label="a 08 forrásfájlt is ír")
    shutil.rmtree(root)
    root = _fl_repo(ctx)
    results = root / FR_CYCLE / "test-report" / "validate" / "round-01" / "results.json"
    data = json.loads(results.read_text(encoding="utf-8"))
    data.pop("code_fingerprint")
    data.pop("code_tree")
    _fr_commit(root, results.relative_to(root).as_posix(), json.dumps(data), "régi results.json")
    _fl_doc_sync(root)
    r = _fr(ctx, root)
    expect(r, 1, "STOP:", "ujjlenyomat nélkül készült", "dirty: true", "egyszer újra kell validálni",
           "számol ujjlenyomatot", "/as-validate input: @specs/cycle-01-x", problems=problems,
           label="ujjlenyomat nélkül")
    if "nem tiszta munkafán futott (dirty: true, " in (r.stdout or ""):
        problems.append("ujjlenyomat nélkül: a régi ok-szöveg áll a kimenetben")
    return done(ctx, problems)


def _fl_skip(ctx):
    """A `skip` ugyanígy: a javító hurok utáni, `dirty: true` zöld kör a `07` commitja után kihagyható
    (`exit 0`); egy kézi kódváltozás után → `exit 1`, a fájl nevével; ujjlenyomat nélkül → `exit 1`."""
    problems = []
    root = _fl_repo(ctx)
    skip = lambda: script(ctx, "pr-round.py", "skip", FR_CYCLE, "--base", "main", cwd=root)  # noqa: E731
    expect(skip(), 0, "SKIP:", problems=problems, label="a 07 után")
    _fr_commit(root, "src/new.py", "N = 2\n", "kézi javítás")
    expect(skip(), 1, "RUN:", "src/new.py", problems=problems, label="kézi kódváltozás")
    shutil.rmtree(root)
    root = _fl_repo(ctx)
    results = root / FR_CYCLE / "test-report" / "validate" / "round-01" / "results.json"
    data = json.loads(results.read_text(encoding="utf-8"))
    data.pop("code_fingerprint")
    _fr_commit(root, results.relative_to(root).as_posix(), json.dumps(data), "régi results.json")
    r = skip()
    expect(r, 1, "RUN:", "ujjlenyomat nélkül készült", "dirty: true", "egyszer újra kell validálni",
           "számol ujjlenyomatot", problems=problems, label="ujjlenyomat nélkül")
    if "nem tiszta munkafán futott (dirty: true, " in (r.stdout or ""):
        problems.append("ujjlenyomat nélkül: a régi ok-szöveg áll a kimenetben")
    return done(ctx, problems)


def _nf_reason(ctx):
    """Az ujjlenyomat nélküli kör megállási oka: a `skip` a kör óta változott kódra az új okot és a
    mostani telepítés „számol” sorát adja; ha a mostani telepítés sem számol (a munkafában egy
    commit nélküli, beágyazott git-tároló — a `worktree_fingerprint()` ilyenkor nem számol), a
    `fresh` és a `skip` a jelentés parancsát adja."""
    problems = []
    root = _fr_repo(ctx, doc_sync=False)
    skip = lambda: script(ctx, "pr-round.py", "skip", FR_CYCLE, "--base", "main", cwd=root)  # noqa: E731
    _fr_commit(root, "src/a.py", "A = 7\n", "kézi javítás")
    expect(skip(), 1, "RUN:", "ujjlenyomat nélkül készült", "kód változott", "egyszer újra kell validálni",
           "számol ujjlenyomatot", problems=problems, label="skip, kódváltozás")
    shutil.rmtree(root)
    root = _fr_repo(ctx)
    results = root / FR_CYCLE / "test-report" / "validate" / "round-01" / "results.json"
    data = json.loads(results.read_text(encoding="utf-8"))
    data["dirty"] = True
    _fr_commit(root, results.relative_to(root).as_posix(), json.dumps(data), "dirty kör")
    (root / "vendor" / "sub").mkdir(parents=True)
    git(root / "vendor" / "sub", "init", "-q")
    if _ff_module().worktree_fingerprint(root, revs=("HEAD",))[0] is not None:
        problems.append("a beágyazott, commit nélküli tároló mellett is számol az ujjlenyomat")
    for label, r in (("fresh, nem számol", _fr(ctx, root)), ("skip, nem számol", skip())):
        expect(r, 1, "ujjlenyomat nélkül készült", "sem számol ujjlenyomatot", "/as-report-alespec-issue",
               problems=problems, label=label)
    return done(ctx, problems)


UT_FILES = (("config/redis/x-invalid/password", "1234567890123"), ("config/redis/x-invalid/username", ""))


def _ut_repo(ctx, doc_sync=True):
    """A projekt-eset: a kör előtt egy tesztfutás nem követett terméke a munkafában (két fájl egy
    `config/redis/<x>-invalid/` mappában, a `HEAD`-ben egy követett testvér-mappa), ezen egy zöld
    teljes kör (a kód ujjlenyomatával és a fájával), a `07` commitja a ciklus mappájával és a
    követett fájlokkal (`git add -u`) — a termék a munkafában marad; teljes flow-ban a `08` commitja."""
    files = {"src/a.py": "A = 1\n", "config/redis/ok/password": "secret\n", "README.md": "# x\n"}
    root = project(ctx, conventions(), cycle="cycle-01-x", files=files, branch="feature/cycle-01-x")
    c = root / FR_CYCLE
    (c / "plan.md").write_text("# Terv\n\n**Telepítést érint:** nem — könyvtár\n", encoding="utf-8")
    (root / "src" / "a.py").write_text("A = 2\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 06-implement - done")
    sha = git(root, "rev-parse", "HEAD").stdout.strip()
    for rel, text in UT_FILES:
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    fp, tree = _ff_module().worktree_fingerprint(root, revs=("HEAD",))
    v = c / "test-report" / "validate"
    (v / "round-01").mkdir(parents=True)
    (v / "validation-report.md").write_text(FR_REPORT, encoding="utf-8")
    (v / "round-01" / "results.json").write_text(json.dumps({
        "commit": sha, "dirty": False, "code_fingerprint": fp, "code_tree": tree, "fingerprint_version": 2,
        "results": [{"kategoria": "unit", "status": "PASS"}]}), encoding="utf-8")
    git(root, "add", "--", FR_CYCLE)
    git(root, "add", "-u")
    git(root, "commit", "-q", "-m", "cycle-01: 07-validate")
    if doc_sync:
        _fl_doc_sync(root)
    return root


def _ut_commit(root, rel, text, msg):
    """Egy fájl commitja `git add -A` nélkül — a nem követett termék a munkafában marad."""
    (root / rel).parent.mkdir(parents=True, exist_ok=True)
    (root / rel).write_text(text, encoding="utf-8")
    git(root, "add", "--", rel)
    git(root, "commit", "-q", "-m", msg)


def _ut_ignore(root):
    (root / ".gitignore").write_text("config/redis/x-invalid/\n", encoding="utf-8")
    git(root, "add", ".gitignore")
    git(root, "commit", "-q", "-m", "gitignore: tesztfutás terméke")


def _fr_untracked_ignored(ctx):
    """A projekt-eset a ciklusvégen: a validált kódban egy tesztfutás nem követett terméke, a commit
    nem vitte → a `fresh` `exit 1`; a `.gitignore`-sor és egy commit után → `exit 0`, újravalidálás
    nélkül (a termék a munkafában marad)."""
    root = _ut_repo(ctx)
    problems = []
    expect(_fr(ctx, root), 1, "config/redis/x-invalid/password", problems=problems, label="a termék a kör fájában")
    _ut_ignore(root)
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label=".gitignore + commit után")
    if not (root / UT_FILES[0][0]).is_file():
        problems.append("a termék eltűnt a munkafából")
    return done(ctx, problems)


def _fr_untracked_left(ctx):
    """`kind: untracked`: a megállás a nem követett fájlokat nevezi meg, a teendő a commit vagy a
    `.gitignore`, utána az `/as-merge-deploy-test` — `/as-validate` nélkül; a vegyes eltérés (egy
    követett fájl is változott) a validálás útja, a nem követett fájlok osztályával; a commitolt
    (változatlan tartalmú) termék után → `exit 0`."""
    problems = []
    root = _ut_repo(ctx)
    sys.path.insert(0, str(SCRIPTS))
    cwd = os.getcwd()
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("_prr_ut", SCRIPTS / "pr-round.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        os.chdir(root)
        res = mod.fresh_decision(FR_CYCLE)
    finally:
        os.chdir(cwd)
        sys.path.pop(0)
    if res.get("kind") != "untracked":
        problems.append(f"a döntés fajtája {res.get('kind')!r}, nem 'untracked'")
    r = _fr(ctx, root)
    expect(r, 1, "STOP:", "nem követett fájlok", "config/redis/x-invalid/password", "config/redis/x-invalid/username",
           ".gitignore", "/as-merge-deploy-test input: @specs/cycle-01-x", "Újravalidálás nem kell",
           problems=problems, label="untracked")
    if "/as-validate" in (r.stdout or ""):
        problems.append("untracked: a kimenet az /as-validate-et kéri")
    _ut_commit(root, "src/a.py", "A = 3\n", "kézi javítás")
    r = _fr(ctx, root)
    expect(r, 1, "/as-validate input: @specs/cycle-01-x", "src/a.py", "nem követett, a commit nem vitte",
           problems=problems, label="vegyes eltérés")
    shutil.rmtree(root)
    root = _ut_repo(ctx)
    git(root, "add", "--", "config/redis/x-invalid")
    git(root, "commit", "-q", "-m", "a termék a kód része")
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label="a termék commitolva")
    return done(ctx, problems)


def _fr_skip_untracked_left(ctx):
    """A `skip` ugyanígy: a nem követett, a commit által nem vitt fájlra `exit 1`, az új okkal (a commit
    vagy a `.gitignore`, „ha nem javítod, a PR-validálás lefut”), parancs nélkül; `.gitignore` után
    → `exit 0`."""
    root = _ut_repo(ctx, doc_sync=False)
    skip = lambda: script(ctx, "pr-round.py", "skip", FR_CYCLE, "--base", "main", cwd=root)  # noqa: E731
    problems = []
    r = skip()
    expect(r, 1, "RUN:", "nem követett fájlok", "config/redis/x-invalid/password", ".gitignore",
           "a PR-validálás lefut", problems=problems, label="skip, untracked")
    if "/as-" in (r.stdout or ""):
        problems.append("skip, untracked: a kimenet parancsot ad")
    _ut_ignore(root)
    expect(skip(), 0, "SKIP:", problems=problems, label="skip, .gitignore után")
    return done(ctx, problems)


def _fr_old_formula_no_tree(ctx):
    """A kör fája nincs meg (másik gépen készült kör): `fingerprint_version` nélkül, a régi képlettel
    (a `.gitignore` még kód) → a `fresh` és a `skip` `exit 1`, a régi képletet nevezi meg, a validálás
    parancsával; `fingerprint_version: 2` és egyező ujjlenyomat mellett → `exit 0`."""
    problems = []
    root = _fr_repo(ctx, doc_sync=False)
    _fr_commit(root, ".gitignore", "*.pyc\n", "gitignore")
    ff = _ff_module()
    results = root / FR_CYCLE / "test-report" / "validate" / "round-01" / "results.json"
    data = json.loads(results.read_text(encoding="utf-8"))
    data["commit"] = git(root, "rev-parse", "HEAD").stdout.strip()
    # a régi képlet: a `.gitignore` is a kódban (a mai képlet ujjlenyomatától eltér)
    data["code_fingerprint"] = "0" * 64
    data["code_tree"] = "1" * 40
    _fr_commit(root, results.relative_to(root).as_posix(), json.dumps(data), "régi results.json")
    skip = lambda: script(ctx, "pr-round.py", "skip", FR_CYCLE, "--base", "main", cwd=root)  # noqa: E731
    expect(_fr(ctx, root), 1, "korábbi képletével", "/as-validate input: @specs/cycle-01-x",
           problems=problems, label="fresh, régi képlet")
    expect(skip(), 1, "RUN:", "korábbi képletével", problems=problems, label="skip, régi képlet")
    data["fingerprint_version"] = 2
    data["code_fingerprint"] = ff.rev_fingerprint("HEAD", root)
    _fr_commit(root, results.relative_to(root).as_posix(), json.dumps(data), "új results.json")
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label="fresh, új képlet, egyezik")
    return done(ctx, problems)


def _rt_untracked_warning(ctx):
    """`run-tests.py` két nem megállító `⚠` sora: a kör elején a validált kódba került, nem követett
    fájl (`--add` / `.gitignore`), a futás után a teszt által a `specs/` alá írt fájl; a `results.json`
    `fingerprint_version: 2`-t hordoz; a kör saját mappája nem jelenik meg."""
    cmd = "`python3 -c \"import pathlib; p=pathlib.Path('specs/cycle-26-x'); p.mkdir(parents=True, exist_ok=True); (p/'out.txt').write_text('x')\"`"
    row = f"| unit | gyors | — | {cmd} | — | — | — | lokális | validate |\n"
    conv = conventions().replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD + row + "\n")
    root = project(ctx, conv, cycle="cycle-01-x", files={"src/a.py": "A = 1\n"})
    (root / "config" / "x").mkdir(parents=True)
    (root / "config" / "x" / "password").write_text("p\n", encoding="utf-8")
    # a futás ELŐTTI fájl: a `run-tests.py` a kezdete − 0,05 s utáni módosítást „a futás írta”-nak veszi —
    # egy közvetlenül előtte írt fájl gyors indulásnál ebbe az ablakba esne (ingadozó eset), ezért régebbi
    old = time.time() - 10
    os.utime(root / "config" / "x" / "password", (old, old))
    rd = "specs/cycle-01-x/test-report/validate/round-01"
    r = script(ctx, "run-tests.py", "conventions.md", "--table-source", "conventions", "--round-dir", rd, cwd=root)
    problems = []
    expect(r, 0, "VERDICT: PASS", "nem követett fájlok kerültek: config/x/password", "--add",
           "a munkafába írt", "specs/cycle-26-x/out.txt", problems=problems, label="a két sor")
    wrote = next((ln for ln in (r.stdout or "").splitlines() if "a munkafába írt" in ln), "")
    if "config/x/password" in wrote or "test-report" in wrote:
        problems.append(f"a futás utáni sor a futás előtti fájlt vagy a kör mappáját is sorolja: {wrote}")
    try:
        data = json.loads((root / rd / "results.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    if data.get("fingerprint_version") != 2:
        problems.append(f"a results.json fingerprint_version-je {data.get('fingerprint_version')!r}")
    return done(ctx, problems)


def _vg_untracked_not_revalidate(ctx):
    """A `07` belépője (`--stage start --folder validate`) a `Kész` ciklusra: a `fresh` `untracked`
    döntése nem a validálás oka → `exit 1`, a ciklusvég teendőjével (`.gitignore`, `/as-merge-deploy-test`)."""
    root = _ut_repo(ctx)
    (root / FR_CYCLE / "spec.md").write_text("# Spec\n\n**Státusz:** Kész\n\n- [x] DoD-01 — kész\n", encoding="utf-8")
    _ut_commit(root, f"{FR_CYCLE}/tasks.md", "# Taskok\n\n**Státusz:** Kész\n\n- [x] T001 kész\n", "cycle-01: tasks")
    git(root, "add", "--", f"{FR_CYCLE}/spec.md")
    git(root, "commit", "-q", "-m", "cycle-01: spec")
    problems = []
    r = _vg_start(ctx, root)
    expect(r, 1, "nem újravalidálás kell", ".gitignore", "/as-merge-deploy-test", problems=problems,
           label="untracked, Kész")
    if "újra-validálása elfogadva" in (r.stdout or ""):
        problems.append("az untracked döntés a validálás oka lett")
    return done(ctx, problems)


def _rt_code_fingerprint(ctx):
    """`run-tests.py`: a `results.json`-ban a `code_fingerprint` (és a `code_tree`), a kategória-tételben a
    `formatum` (a futtatási tábla `Formátum` cellája); a `--append` menet
    ugyanazon a kódon hozzáfűz (`exit 0`); egy új, nem követett fájl után `exit 2`, a hiba sorában a
    fájl neve és a `.gitignore` javaslata."""
    row = "| unit | gyors | — | `python3 -c pass` | — | — | — | lokális | validate |\n"
    conv = conventions().replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD + row + "\n")
    root = project(ctx, conv, cycle="cycle-01-x", files={"src/a.py": "A = 1\n"})
    rd = "specs/cycle-01-x/test-report/validate/round-01"
    run = lambda *extra: script(ctx, "run-tests.py", "conventions.md", "--table-source", "conventions",  # noqa: E731
                                "--round-dir", rd, *extra, cwd=root)
    problems = []
    expect(run(), 0, "VERDICT: PASS", problems=problems, label="az első menet")
    try:
        data = json.loads((root / rd / "results.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    if not re.fullmatch(r"[0-9a-f]{64}", str(data.get("code_fingerprint") or "")) or not data.get("code_tree"):
        problems.append(f"a results.json-ban nincs code_fingerprint / code_tree: {sorted(data)}")
    fmts = [r.get("formatum") for r in data.get("results") or []]
    if not fmts or not all(isinstance(f, str) and f for f in fmts):
        problems.append(f"a results.json kategória-tételében nincs `formatum`: {fmts}")
    expect(run("--append"), 0, problems=problems, label="--append ugyanazon a kódon")
    (root / "src" / "build.out").write_text("x\n", encoding="utf-8")
    expect(run("--append"), 2, "code_fingerprint", "src/build.out", ".gitignore",
           problems=problems, label="--append egy új, nem követett fájllal")
    return done(ctx, problems)

def _rt_junit_glob(ctx):
    """`run-tests.py`: a `Result file` cellája glob (`build/TEST-*.xml`) — MINDEN friss találat a
    kategória almappájába (`<kör>/unit/`) kerül a saját nevén (nem egy `TEST-*.xml` nevű fájlba), és a
    darabszám mindegyikből összeadódik (két osztály: 2 + 1 eset → `passed: 3`); egy második kategória
    azonos nevű mintája (`build2/TEST-*.xml`) a saját almappájába kerül, és nem olvassa az elsőét."""
    row = ("| unit | gyors | — | `python3 gen.py` | `build/TEST-*.xml` | junit | — | lokális | validate |\n"
           "| integration | gyors | — | `python3 gen2.py` | `build2/TEST-*.xml` | junit | — | lokális | validate |\n")
    conv = conventions().replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD + row + "\n")
    suite = ('<testsuite name="{n}" tests="{t}" failures="0" errors="0" skipped="0">'
             + '<testcase classname="{n}" name="a" time="0.01"/>' * 1 + '{more}</testsuite>')
    gen = ("from pathlib import Path\n"
           "Path('build').mkdir(exist_ok=True)\n"
           f"Path('build/TEST-A.xml').write_text({suite.format(n='A', t=2, more='<testcase classname="A" name="b" time="0.01"/>')!r})\n"
           f"Path('build/TEST-B.xml').write_text({suite.format(n='B', t=1, more='')!r})\n")
    gen2 = ("from pathlib import Path\n"
            "Path('build2').mkdir(exist_ok=True)\n"
            f"Path('build2/TEST-C.xml').write_text({suite.format(n='C', t=1, more='')!r})\n")
    root = project(ctx, conv, cycle="cycle-01-x", files={"src/a.py": "A = 1\n", "gen.py": gen, "gen2.py": gen2,
                                                          ".gitignore": "build/\nbuild2/\n"})
    rd = "specs/cycle-01-x/test-report/validate/round-01"
    problems = []
    expect(script(ctx, "run-tests.py", "conventions.md", "--table-source", "conventions",
                  "--round-dir", rd, cwd=root), 0, "VERDICT: PASS", problems=problems, label="glob")
    names = sorted(f.name for f in (root / rd / "unit").glob("TEST-*"))
    if names != ["TEST-A.xml", "TEST-B.xml"]:
        problems.append(f"a unit almappában nem a két fájl a saját nevén: {names}")
    if sorted(f.name for f in (root / rd / "integration").glob("TEST-*")) != ["TEST-C.xml"]:
        problems.append("az integration almappában nem csak a saját fájlja van")
    if list((root / rd).glob("TEST-*")):
        problems.append("a kör gyökerébe is került eredményfájl")
    try:
        entries = json.loads((root / rd / "results.json").read_text(encoding="utf-8"))["results"]
        entry, entry2 = entries[0], entries[1]
    except (OSError, ValueError, KeyError, IndexError):
        entry, entry2 = {}, {}
    if entry.get("passed") != 3:
        problems.append(f"a darabszám nem a két fájl összege (3): {entry.get('passed')}")
    if entry2.get("passed") != 1:
        problems.append(f"a második kategória darabszáma nem 1: {entry2.get('passed')}")
    if not str(entry.get("eredmeny", "")).endswith("unit/TEST-*.xml"):
        problems.append(f"az eredmeny nem a minta a kategória almappájában: {entry.get('eredmeny')}")
    if not str(entry2.get("eredmeny", "")).endswith("integration/TEST-C.xml"):
        problems.append(f"a második kategória eredmeny-e nem a saját almappája: {entry2.get('eredmeny')}")
    return done(ctx, problems)

def _rt_failed_round(ctx):
    """Egy validálási kör (`round-NN`) bukott `results.json`-ja nem írható felül egy
    újrafuttatással: `exit 2`, az új kör parancsával; az új kör mappája (`round-02`) fut;
    a nem `round-NN` mappa (a `06` futása) felülírható."""
    row = "| unit | gyors | — | `python3 -c \"import sys; sys.exit(int(open('rc').read()))\"` | — | — | — | lokális | validate |\n"
    conv = conventions().replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD + row + "\n")
    root = project(ctx, conv, cycle="cycle-01-x", files={"src/a.py": "A = 1\n", "rc": "1"})
    base = "specs/cycle-01-x/test-report"
    run = lambda rd: script(ctx, "run-tests.py", "conventions.md", "--table-source", "conventions",  # noqa: E731
                            "--round-dir", rd, cwd=root)
    problems = []
    r = run(f"{base}/validate/round-01")
    if r.returncode == 0:
        problems.append("a bukó parancs zöld lett")
    (root / "rc").write_text("0", encoding="utf-8")
    expect(run(f"{base}/validate/round-01"), 2, "round-log.py open", problems=problems, label="a bukott kör felülírása")
    expect(run(f"{base}/validate/round-02"), 0, "VERDICT: PASS", problems=problems, label="új kör")
    (root / "rc").write_text("1", encoding="utf-8")
    run(f"{base}/implement")
    (root / "rc").write_text("0", encoding="utf-8")
    expect(run(f"{base}/implement"), 0, "VERDICT: PASS", problems=problems, label="a 06 mappája")
    return done(ctx, problems)

def _ff_ignored_excluded_dir(ctx):
    """A kód-ujjlenyomat (`framework_files.worktree_fingerprint`) akkor is számol, ha a kizárt
    mappák egyike (`test-runs/`) gitignore-olt és létezik — a `git add` kizáró pathspec-je ott
    hibával állna meg, és az ujjlenyomat csendben elmaradna."""
    root = project(ctx, conventions(), cycle="cycle-01-x", files={"src/a.py": "A = 1\n"})
    (root / ".gitignore").write_text("test-runs/\n", encoding="utf-8")
    git(root, "add", ".gitignore")
    git(root, "commit", "-q", "-m", "gitignore")
    (root / "test-runs" / "unit").mkdir(parents=True)
    (root / "test-runs" / "unit" / "x.log").write_text("x\n", encoding="utf-8")
    probe = ("import sys; sys.path.insert(0, sys.argv[1])\nimport framework_files\n"
             "print(framework_files.worktree_fingerprint(sys.argv[2], revs=('HEAD',))[0])\n")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS), str(root)], cwd=root, stdin_devnull=True, timeout=60)
    ok = re.fullmatch(r"[0-9a-f]{64}", r.stdout.strip() or "")
    return done(ctx, [] if ok else [f"nincs ujjlenyomat: {r.stdout.strip()!r} — {(r.stderr or '').strip()[-200:]}"])


def _ff_gitignore_not_code(ctx):
    """A `.gitignore` nem kód: egy új `.gitignore`-sor (a gyökérben és egy almappában) a munkafa és a
    commit ujjlenyomatát sem változtatja meg; egy forrásfájl változása igen."""
    ff = _ff_module()
    root = project(ctx, conventions(), cycle="cycle-01-x", files={"src/a.py": "A = 1\n", ".gitignore": "*.pyc\n"})
    problems = []
    before = ff.worktree_fingerprint(root, revs=("HEAD",))[0]
    head = ff.rev_fingerprint("HEAD", root)
    (root / ".gitignore").write_text("*.pyc\ntmp-out/\n", encoding="utf-8")
    (root / "src" / ".gitignore").write_text("*.log\n", encoding="utf-8")
    if ff.worktree_fingerprint(root, revs=("HEAD",))[0] != before:
        problems.append("a munkafa ujjlenyomata a .gitignore-sor miatt megváltozott")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "gitignore")
    if ff.rev_fingerprint("HEAD", root) != head:
        problems.append("a commit ujjlenyomata a .gitignore miatt megváltozott")
    (root / "src" / "a.py").write_text("A = 2\n", encoding="utf-8")
    if ff.worktree_fingerprint(root, revs=("HEAD",))[0] == before:
        problems.append("a forrásfájl változása nem látszik az ujjlenyomatban")
    return done(ctx, problems)


def _ff_ignored_untracked_dropped(ctx):
    """`tree_fingerprint`: a kör fájában lévő, a kör commitjában és a `HEAD`-ben nem lévő, most
    ignorált út kimarad (a tesztfutás terméke + `.gitignore`-sor → egyezés); a `HEAD`-ben lévő,
    ignorált minta alá eső követett fájl nem marad ki; a zöld kör után `git rm` + `.gitignore` →
    eltérés (a kör commitjában benne volt)."""
    ff = _ff_module()
    root = project(ctx, conventions(), cycle="cycle-01-x",
                   files={"src/a.py": "A = 1\n", "config/redis/ok/password": "secret\n"})
    commit = git(root, "rev-parse", "HEAD").stdout.strip()
    for rel, text in (("config/redis/x-invalid/password", "1234567890123"), ("config/redis/x-invalid/username", "")):
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    fp, tree = ff.worktree_fingerprint(root, revs=("HEAD",))
    problems = []
    if not tree:
        return done(ctx, ["nincs a munkafának fája"])
    bases = (commit, "HEAD")
    same = lambda: (ff.tree_fingerprint(tree, root, revs=("HEAD", commit), bases=bases)  # noqa: E731
                    == ff.tree_fingerprint("HEAD", root, revs=("HEAD", commit), bases=bases))
    if same():
        problems.append("a nem követett, nem ignorált termék mellett is egyezik")
    (root / ".gitignore").write_text("config/redis/x-invalid/\n", encoding="utf-8")
    git(root, "add", ".gitignore")
    git(root, "commit", "-q", "-m", "gitignore")
    if not same():
        problems.append("a .gitignore-sor után sem egyezik (a termék nem maradt ki)")
    # a HEAD-ben lévő, ignorált minta alá eső követett fájl kód marad
    (root / ".gitignore").write_text("config/redis/x-invalid/\nconfig/redis/ok/\n", encoding="utf-8")
    entries = ff.tree_entries("HEAD", root, revs=("HEAD",), bases=("HEAD",)) or {}
    if "config/redis/ok/password" not in entries:
        problems.append("a követett, most ignorált fájl kimaradt a kódból")
    # a zöld kör után törölt és gitignore-olt követett fájl nem rejtőzik el
    git(root, "rm", "-q", "--cached", "config/redis/ok/password")
    git(root, "add", ".gitignore")
    git(root, "commit", "-q", "-m", "rm + gitignore")
    if same():
        problems.append("a zöld kör után törölt és gitignore-olt követett fájl elrejtőzött")
    return done(ctx, problems)


def _ff_racy_index(ctx):
    """Az ideiglenes index a valódi index módosítási idejét megtartja: egy, az index írásával azonos
    időben módosított, azonos méretű fájl új tartalma kerül a fába (a „racy git” eset, a valódi
    index és a fájl módosítási idejének egyenlővé tételével kikényszerítve; a `ctime` hatását a
    `core.trustctime=false` és a `core.checkStat=minimal` kapcsolja ki)."""
    ff = _ff_module()
    root = project(ctx, conventions(), cycle="cycle-01-x", files={"src/a.py": "x=1\n"})
    git(root, "config", "core.trustctime", "false")
    git(root, "config", "core.checkStat", "minimal")
    f = root / "src" / "a.py"
    index = root / ".git" / "index"
    past = (int(f.stat().st_mtime) - 30) * 10**9
    os.utime(f, ns=(past, past))
    git(root, "add", "-A")
    f.write_text("x=2\n", encoding="utf-8")
    os.utime(f, ns=(past, past))
    os.utime(index, ns=(past, past))
    tree = ff.worktree_tree(root)
    blob = git(root, "rev-parse", f"{tree}:src/a.py").stdout.strip() if tree else ""
    want = subprocess.run(["git", "hash-object", "--stdin"], input="x=2\n", capture_output=True,
                          text=True).stdout.strip()
    return done(ctx, [] if blob == want else [f"a fában a régi tartalom áll (blob {blob[:7]}, várt {want[:7]})"])



def _vg_start(ctx, root):
    return script(ctx, "validate-gate-check.py", FR_CYCLE, "--stage", "start", "--folder", "validate",
                  "--conventions", "conventions.md", cwd=root)


def _vg_revalidate(ctx):
    """A `07` belépője a validált (`Kész`) ciklusra: a szinkron után (a fő ág behozva, a kör
    commitja nincs az ágon) `exit 0`; a `fresh` zöldje mellett `exit 1` (nincs ok); be nem hozott
    fő ágnál `exit 1` a szinkron parancsával; elérhetetlen `origin` mellett `exit 1` a fetch
    hibájának okával (nincs csendes elfogadás)."""
    def repo():
        if (ctx.workdir / "proj").exists():
            shutil.rmtree(ctx.workdir / "proj")
        root = _fr_repo(ctx)
        (root / FR_CYCLE / "spec.md").write_text("# Spec\n\n**Státusz:** Kész\n\n- [x] DoD-01 — kész\n",
                                                 encoding="utf-8")
        _fr_commit(root, f"{FR_CYCLE}/tasks.md", "# Taskok\n\n**Státusz:** Kész\n\n- [x] T001 kész\n",
                   "cycle-01: tasks")
        return root
    problems = []
    root = repo()
    expect(_vg_start(ctx, root), 1, "nincs ok az újra-validálásra", problems=problems, label="Kész, fresh zöld")
    _fr_commit(root, "src/m.py", "M = 1\n", "más ciklus", branch="main")
    git(root, "switch", "-q", "feature/cycle-01-x")
    expect(_vg_start(ctx, root), 1, "/as-synchronize input: @specs/cycle-01-x", problems=problems,
           label="Kész, nincs behozva")
    git(root, "rebase", "-q", "main")
    expect(_vg_start(ctx, root), 0, "újra-validálása elfogadva", problems=problems, label="Kész, a szinkron után")
    root = repo()
    git(root, "remote", "add", "origin", str(ctx.workdir / "nincs-ilyen.git"))
    expect(_vg_start(ctx, root), 1, "git fetch origin main", problems=problems, label="Kész, elérhetetlen origin")
    return done(ctx, problems)


def _vg_no_fingerprint(ctx):
    """A `07` belépője (`--stage start --folder validate`): ujjlenyomat nélküli utolsó zöld teljes kör
    mellett egy nem megállító sor (`exit 0`); ujjlenyomatos körnél és `--folder dev-test` mellett
    nincs sor; `Kész` `tasks.md` és ujjlenyomat nélküli, `dirty: true` kör mellett pontosan egy sor."""
    word = "ujjlenyomat nélkül készült"
    tasks = "# Taskok\n\n**Státusz:** {}\n\n- [x] T001 kész\n"
    spec = "# Spec\n\n**Státusz:** Kész\n\n- [x] DoD-01 — kész\n"
    problems = []
    root = _fr_repo(ctx)
    (root / FR_CYCLE / "spec.md").write_text(spec, encoding="utf-8")
    _fr_commit(root, f"{FR_CYCLE}/tasks.md", tasks.format("Validálásra kész"), "cycle-01: tasks")
    r = _vg_start(ctx, root)
    expect(r, 0, word, "számol ujjlenyomatot", problems=problems, label="ujjlenyomat nélküli kör")
    r = script(ctx, "validate-gate-check.py", FR_CYCLE, "--stage", "start", "--folder", "dev-test",
               "--conventions", "conventions.md", cwd=root)
    if word in (r.stdout or ""):
        problems.append("--folder dev-test: a sor megjelent")
    results = root / FR_CYCLE / "test-report" / "validate" / "round-01" / "results.json"
    data = json.loads(results.read_text(encoding="utf-8"))
    data["dirty"] = True
    _fr_commit(root, results.relative_to(root).as_posix(), json.dumps(data), "dirty kör")
    _fr_commit(root, f"{FR_CYCLE}/tasks.md", tasks.format("Kész"), "cycle-01: tasks kész")
    r = _vg_start(ctx, root)
    expect(r, 0, "újra-validálása elfogadva", word, problems=problems, label="Kész, ujjlenyomat nélkül")
    if (r.stdout or "").count(word) != 1:
        problems.append(f"Kész, ujjlenyomat nélkül: a sor {(r.stdout or '').count(word)}× áll, nem egyszer")
    shutil.rmtree(root)
    root = _fl_repo(ctx)
    (root / FR_CYCLE / "spec.md").write_text(spec, encoding="utf-8")
    _fr_commit(root, f"{FR_CYCLE}/tasks.md", tasks.format("Validálásra kész"), "cycle-01: tasks")
    r = _vg_start(ctx, root)
    if word in (r.stdout or ""):
        problems.append("ujjlenyomatos kör: a sor megjelent")
    return done(ctx, problems)


def _pcl_sync_validated(ctx):
    """A szinkron átadása egy validált ciklusnál (a `validate/` zöld teljes kör): teljes flow-ban
    az `/as-validate`, quick-flow-ban az `/as-validate-quick-flow` — nem az `/as-analyze`."""
    problems = []
    for quick, want in ((False, "/as-validate input: @specs/cycle-01-x"),
                        (True, "/as-validate-quick-flow input: @specs/cycle-01-x")):
        if (ctx.workdir / "proj").exists():
            shutil.rmtree(ctx.workdir / "proj")
        root = _fr_repo(ctx, quick=quick)
        if quick:
            (root / FR_CYCLE / "spec-plan.md").write_text("# Spec\n\n**Státusz:** Kész\n", encoding="utf-8")
        else:
            (root / FR_CYCLE / "analyze").mkdir(exist_ok=True)
            (root / FR_CYCLE / "analyze" / "analyze-report.md").write_text("# Analízis\n\n**Státusz:** PASS\n",
                                                                          encoding="utf-8")
        r = script(ctx, "phase-close.py", "--phase", "synchronize-cycle", "--result", "pass",
                   "--cycle", FR_CYCLE, cwd=root)
        label = "quick-flow" if quick else "teljes flow"
        expect(r, 0, want, problems=problems, label=label)
        if "/as-analyze" in (r.stdout or "") or "/as-quick-flow input" in (r.stdout or ""):
            problems.append(f"{label}: a validált ciklus újraelemzésre / a quick-flow elejére ment")
    return done(ctx, problems)


# ── a dev-teszt csak a telepített példány elleni teszt ───────────────────────

DT_READY = ("**Deploy állapota:** `ready`\n**Build és deploy parancs:** `./deploy.sh {version}`\n"
            "**Health-check:** `curl -fsS https://dev01.example/health`\n**Visszaállító parancs:** `./rollback.sh`\n"
            "**package-smoke:** none — a teszt-projekt nem épít csomagot\n")
DT_HEAD = ("| Kategória | Típus | Előfeltétel | Parancs | Eredmény | Formátum | Takarítás | Környezet | Fázis |\n"
           "|---|---|---|---|---|---|---|---|---|\n")
DT_ENVS = {"hu-lokalis": "lokális", "en-local": "local", "ures": "", "vegyes": "lokális + remote"}


def _dt_row(kat, env, phase="dev-test"):
    return f"| {kat} | nehéz | — | `python3 -c pass` | — | junit | — | {env} | {phase} |\n"


def _dt_conv(table):
    conv = conventions(dev="ready").replace("**Deploy állapota:** `ready`\n", DT_READY)
    return conv.replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD + table + "\n")


def _dt_plan_gate(ctx):
    """A terv kapuja: a lokális `dev-test` sor (`lokális`, `local`, üres, `lokális + remote`) `Must fix`
    (`PH3`); a `remote` sor és a nem `dev-test` lokális sor átmegy."""
    plan = "## {machine_run_table}\n\n" + DT_HEAD.replace("{", "{{").replace("}", "}}")
    cases = []
    for env in list(DT_ENVS.values()) + ["remote (dev01)"]:
        cases.append({"check": "devtest_env", "secs": ["machine_run_table"], "plan": plan + _dt_row("e2e", env)})
    cases.append({"check": "devtest_env", "secs": ["machine_run_table"],
                  "plan": plan + _dt_row("unit", "lokális", "implement, validate")})
    r, out = _ag_probe(ctx, cases)
    problems = []
    if out is None:
        problems.append(f"a próba nem futott: {(r.stdout + r.stderr)[-300:]}")
        return done(ctx, problems)
    for (name, _env), got in zip(DT_ENVS.items(), out):
        if ["PH3", "03b"] not in got:
            problems.append(f"{name}: a lokális dev-test sor nem Must fix ({got})")
    if out[4] or out[5]:
        problems.append(f"a remote / a nem dev-test sor is bukik: {out[4]} / {out[5]}")
    return done(ctx, problems)


def _dt_lint(ctx):
    """`run-tests.py --lint`: a lokális `dev-test` sor `exit 1` (`Környezet`), a `remote` sor zöld."""
    problems = []
    for name, env in list(DT_ENVS.items()) + [("remote", "remote (dev01)")]:
        if (ctx.workdir / "proj").exists():
            shutil.rmtree(ctx.workdir / "proj")
        root = project(ctx, _dt_conv(_dt_row("e2e", env)), vcs=False)
        r = script(ctx, "run-tests.py", "conventions.md", "--table-source", "conventions", "--lint", cwd=root)
        if name == "remote":
            expect(r, 0, "VERDICT: PASS", problems=problems, label="remote")
        else:
            expect(r, 1, "telepített példány", "Környezet", problems=problems, label=name)
    return done(ctx, problems)


def _dt_phase(ctx):
    """`run-tests.py --phase dev-test`: a projekt-tábla lokális kategóriája a futás előtt `exit 3`, a
    saját jelölő-sorral (nem a cellahiba szövegével); a `remote` kategória nem áll meg rajta."""
    problems = []
    table = _dt_row("e2e-local", "lokális", "—") + _dt_row("e2e-remote", "remote (dev01)", "—")
    root = project(ctx, _dt_conv(table), vcs=False)
    r = script(ctx, "run-tests.py", "--table-source", "conventions", "--phase", "dev-test", "--only", "e2e-local",
               "--round-dir", "out", "--dry-run", cwd=root)
    expect(r, 3, "DEV-TESZT: LOKÁLIS KATEGÓRIA", "e2e-local", "telepített példány", problems=problems,
           label="lokális kategória")
    if "cella" in (r.stdout + r.stderr).split("Ez nem cellahiba")[0]:
        problems.append("a lokális kategória a cellahiba szövegét kapta")
    r = script(ctx, "run-tests.py", "--table-source", "conventions", "--phase", "dev-test", "--only", "e2e-remote",
               "--round-dir", "out", "--dry-run", cwd=root)
    expect(r, 0, "e2e-remote", problems=problems, label="remote kategória")
    return done(ctx, problems)


# ── a dev-teszt riportja (`dev-test-report.md`) ──────────────────────────────

DTR_DIR = "specs/cycle-01-x/test-report/dev-test"


def _dtr_project(ctx, code=1, out="4 passed, 1 failed"):
    """`ready` deploy, a projekt-táblában egy távoli `dev-test` sor, amely a `t.py`-t futtatja (a
    kimenete a darabszám, a kilépő kódja a bukás); a visszaállító parancs egy zöld script."""
    table = "| e2e-remote | nehéz | — | `python3 t.py` | — | text | — | remote (dev01) | dev-test |\n"
    root = project(ctx, _dt_conv(table), vcs=False, cycle="cycle-01-x")
    _dtr_tests(root, code, out)
    (root / "rollback.sh").write_text("#!/bin/sh\necho visszaallitva\n", encoding="utf-8")
    (root / "rollback.sh").chmod(0o755)
    return root


def _dtr_tests(root, code, out):
    (root / "t.py").write_text(f"print({out!r})\nraise SystemExit({code})\n", encoding="utf-8")


def _dtr_run(ctx, root, *extra):
    return script(ctx, "run-tests.py", "--table-source", "conventions", "--conventions", "conventions.md",
                  "--phase", "dev-test", "--round-dir", DTR_DIR, *extra, cwd=root)


def _dtr_attempt(ctx, root):
    return script(ctx, "run-tests.py", "--conventions", "conventions.md", "--dev-test-attempt", DTR_DIR, cwd=root)


def _dtr_text(root):
    path = root / DTR_DIR / "dev-test-report.md"
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def _dtr_blocks(text):
    return re.split(r"(?m)^(?=## Kísérlet )", text)[1:]


# ── a dev deploy a validálásban (`run-tests.py --dev-deploy`) ─────────────────

DD_ROUND = "specs/cycle-01-x/test-report/validate/round-01"
DD_PLAN = ("# Terv\n\n## Környezeti koordináták\n\n### Telepítés\n\n**Telepítést érint:** {affected}\n"
           "**Telepítés kipróbálása a validálásban:** {trial}\n\n"
           "## Gépi futtatási tábla\n\n" + "| Kategória | Típus | Előfeltétel | Parancs | Eredmény | Formátum | Takarítás "
           "| Környezet | Fázis |\n|---|---|---|---|---|---|---|---|---|\n"
           "| unit | gyors | — | `python3 -c pass` | — | text | — | lokális | validate |\n")
DD_READY = ("**Deploy állapota:** `ready`\n**Build és deploy parancs:** `./deploy.sh {version}`\n"
            "**Health-check:** `./health.sh`\n**Rollout-időkorlát:** 1s\n**Visszaállító parancs:** `./rollback.sh`\n"
            "**Hiba-diagnosztika:** `./diag.sh`\n**package-smoke:** none — a teszt-projekt nem épít csomagot\n")


def _dd_project(ctx, deploy=0, health=0, tests=0, devval="`yes`", route="`all`", pr="no", affected="igen — új kulcs",
                last=True, precheck=None, vcs=False, dev="ready", trial="igen — a validálás kipróbálja"):
    """Egy teljes flow-s ciklus (`plan.md` a `Telepítést érint` mezővel), `ready` deploy csonk
    parancsokkal (a deploy a kapott verziót a `deployed.txt`-be írja), a projekt-tábla egy távoli
    `dev-test` sorával (`t.py`), `VERSION` `1.2.3`, és — ha `last` — egy korábbi sikeres deploy nyoma."""
    conv = conventions(dev=dev, devval=devval, route=route, pr=pr)
    ready = DD_READY + (f"**Előfeltétel-ellenőrzés:** `{precheck}`\n" if precheck else "")
    conv = conv.replace("**Deploy állapota:** `ready`\n", ready) if dev == "ready" else conv
    conv = conv.replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD
                        + "| e2e-remote | nehéz | — | `python3 t.py` | — | text | — | remote (dev01) | dev-test |\n\n")
    files = {"specs/cycle-01-x/plan.md": DD_PLAN.format(affected=affected, trial=trial), "VERSION": "1.2.3\n",
             "deploy.sh": f"#!/bin/sh\necho \"$1\" > deployed.txt\nexit {deploy}\n",
             "health.sh": f"#!/bin/sh\nexit {health}\n", "rollback.sh": "#!/bin/sh\necho visszaallitva\n",
             "diag.sh": "#!/bin/sh\necho diag > \"$AS_DIAG_DIR/deploy-snapshot.md\"\n",
             "t.py": f"print({('3 passed' if tests == 0 else '2 passed, 1 failed')!r})\nraise SystemExit({tests})\n"}
    if last:
        files[".alespec-env/deploy.env"] = "DEPLOY_LAST_SUCCESS=2026-10-01 1.2.2\n"
    root = project(ctx, conv, vcs=vcs, cycle="cycle-01-x", files=files)
    for name in ("deploy.sh", "health.sh", "rollback.sh", "diag.sh"):
        (root / name).chmod(0o755)
    return root


def _dd_run(ctx, root, round_dir=DD_ROUND, *extra):
    return script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--conventions", "conventions.md",
                  "--round-dir", round_dir, "--dev-deploy", *extra, cwd=root)


def _dd_entry(root, round_dir=DD_ROUND):
    try:
        res = json.loads((root / round_dir / "results.json").read_text(encoding="utf-8")).get("results", [])
    except (OSError, ValueError):
        return None
    return next((e for e in res if e.get("kategoria") == "dev-deploy"), None)


def _dd_pass(ctx):
    """A zöld dev deploy: `--dry-run` a döntést írja (`DEV-DEPLOY: igen`, deploy nélkül); a lépés
    `exit 0`, a deploy a ciklus-címkével fut (`1.2.3-cycle-01-…`), a `dev-test` sor a telepítés után
    fut, a `round-01/dev-deploy/` mappában a riport és a naplók, a `results.json` `dev-deploy` sora
    `PASS`; a `DEPLOY_LAST_SUCCESS` változatlan, visszaállítás nincs."""
    problems = []
    root = _dd_project(ctx)
    r = _dd_run(ctx, root, DD_ROUND, "--dry-run")
    expect(r, 0, "DEV-DEPLOY: igen", "1.2.3-cycle-01-", problems=problems, label="--dry-run")
    if (root / "deployed.txt").exists():
        problems.append("--dry-run: a deploy lefutott")
    r = _dd_run(ctx, root)
    expect(r, 0, "dev-deploy", "PASS", "VERDICT: PASS", problems=problems, label="zöld")
    out = root / DD_ROUND / "dev-deploy"
    for name in ("dev-deploy.md", "deploy.log", "health.log", "dev-test.log", "results.json"):
        if not (out / name).is_file():
            problems.append(f"zöld: hiányzik: dev-deploy/{name}")
    if not (root / "deployed.txt").is_file() or not (root / "deployed.txt").read_text().startswith("1.2.3-cycle-01-"):
        problems.append("zöld: a deploy nem a ciklus-címkével futott")
    e = _dd_entry(root)
    if not e or e.get("status") != "PASS" or e.get("passed") != 3:
        problems.append(f"zöld: a results.json dev-deploy sora: {e}")
    if (root / ".alespec-env" / "deploy.env").read_text() != "DEPLOY_LAST_SUCCESS=2026-10-01 1.2.2\n":
        problems.append("zöld: a DEPLOY_LAST_SUCCESS megváltozott")
    if (out / "rollback.log").exists():
        problems.append("zöld: visszaállítás futott")
    return done(ctx, problems)


def _dd_skip_reasons(ctx):
    """A kimondott kimaradások (`exit 0`, `results.json` `NOT_RUN` okkal, deploy nélkül): a ciklus nem
    érinti a telepítést; `undecided` (a pótlás parancsával); `no — <indok>`; `no-pr` útvonal PR-es
    projektben; nem `ready` deploy."""
    problems = []
    variants = [(dict(affected="nem — csak kód"), "nem érinti a telepítést"),
                (dict(devval="`undecided`", route="—"), "/as-project-setup deploy"),
                (dict(devval="`no — kézzel teszteljük`", route="—"), "kézzel teszteljük"),
                (dict(route="`no-pr`", pr="yes"), "PR submission: yes"),
                (dict(dev="needed"), "Deploy állapota")]
    for i, (kw, needle) in enumerate(variants):
        root = _dd_project(ctx, **kw)
        r = _dd_run(ctx, root)
        expect(r, 0, needle, "VERDICT: PASS", problems=problems, label=f"kimaradás {i}: {needle}")
        e = _dd_entry(root)
        if not e or e.get("status") != "NOT_RUN" or not e.get("kimaradas"):
            problems.append(f"kimaradás {i}: a results.json sora: {e}")
        if (root / "deployed.txt").exists():
            problems.append(f"kimaradás {i}: a deploy lefutott")
        shutil.rmtree(root)
    return done(ctx, problems)


def _dd_fail_diag(ctx):
    """A bukott dev-teszt a telepített példányon: `exit 1`, a `results.json` `dev-deploy` sora `FAIL` a
    bukott darabszámmal, a diagnosztika lefutott (`dev-deploy/diagnostics.log`, a `deploy-snapshot.md`
    az `AS_DIAG_DIR`-be), visszaállítás nincs (az a hurok megállásáé); a bukott health-check is `exit 1`."""
    problems = []
    root = _dd_project(ctx, tests=1)
    r = _dd_run(ctx, root)
    expect(r, 1, "VERDICT: FAIL", "a dev-teszt bukott", problems=problems, label="bukott dev-teszt")
    out = root / DD_ROUND / "dev-deploy"
    e = _dd_entry(root)
    if not e or e.get("status") != "FAIL" or e.get("failed") != 1:
        problems.append(f"bukott dev-teszt: a results.json sora: {e}")
    if not (out / "diagnostics.log").is_file() or not (out / "deploy-snapshot.md").is_file():
        problems.append("bukott dev-teszt: a diagnosztika nem futott")
    if (out / "rollback.log").exists():
        problems.append("bukott dev-teszt: a visszaállítás a hurok előtt lefutott")
    shutil.rmtree(root)
    root = _dd_project(ctx, health=1)
    r = _dd_run(ctx, root)
    expect(r, 1, "health-check", problems=problems, label="bukott health-check")
    return done(ctx, problems)


def _dd_env_error(ctx):
    """Környezeti hiba (`exit 4`, `ENV`, nem javító tétel): a bukott előfeltétel-ellenőrzés (deploy
    nélkül); a deploy-lánc első futásának bukott deployja (`DEPLOY_LAST_SUCCESS` nélkül)."""
    problems = []
    root = _dd_project(ctx, precheck="false")
    r = _dd_run(ctx, root)
    expect(r, 4, "VERDICT: ENV", "előfeltétel-ellenőrzés", problems=problems, label="előfeltétel")
    if (root / "deployed.txt").exists():
        problems.append("előfeltétel: a deploy lefutott")
    shutil.rmtree(root)
    root = _dd_project(ctx, deploy=1, last=False)
    r = _dd_run(ctx, root)
    expect(r, 4, "VERDICT: ENV", "első futása", problems=problems, label="a lánc első futása")
    e = _dd_entry(root)
    if not e or e.get("status") != "ENV":
        problems.append(f"a lánc első futása: a results.json sora: {e}")
    shutil.rmtree(root)
    root = _dd_project(ctx, deploy=1)
    expect(_dd_run(ctx, root), 1, "a deploy bukott", problems=problems, label="bukott deploy, nem első futás")
    return done(ctx, problems)


def _dd_rollback_on_stop(ctx):
    """A visszaállítás a hurok megállásakor: a kör-mappára (`test-report/validate`) hívott
    `--deploy-failure` a legutolsó telepítő kör `dev-deploy/` mappájába a diagnosztikát és a
    `rollback.log`-ot írja, a `dev-deploy.md`-be a Visszaállítás sorát, `exit 0` (kísérlet-blokk
    nélkül); ha a validálás nem telepített, `exit 0` és „nincs mit visszaállítani”."""
    problems = []
    root = _dd_project(ctx, tests=1)
    _dd_run(ctx, root)
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-failure",
               "specs/cycle-01-x/test-report/validate", cwd=root)
    expect(r, 0, "rollback.log", problems=problems, label="megállás a bukott kör után")
    out = root / DD_ROUND / "dev-deploy"
    if not (out / "rollback.log").is_file() or "### Visszaállítás" not in (out / "dev-deploy.md").read_text():
        problems.append("megállás: nincs rollback.log vagy Visszaállítás sor")
    shutil.rmtree(root)
    root = _dd_project(ctx, devval="`no — kézzel`", route="—")
    _dd_run(ctx, root)
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-failure",
               "specs/cycle-01-x/test-report/validate", cwd=root)
    expect(r, 0, "nincs mit visszaállítani", problems=problems, label="telepítés nélkül")
    return done(ctx, problems)


def _dd_pr_validate_skip(ctx):
    """A PR köre (`pr-validate`) nem telepít a dev-környezetre: `exit 0`, a kimaradás okával, `all`
    útvonal mellett is; deploy nem fut."""
    problems = []
    root = _dd_project(ctx, pr="yes")
    r = _dd_run(ctx, root, "specs/cycle-01-x/test-report/pr-validate/round-01")
    expect(r, 0, "PR köre nem telepít", problems=problems, label="pr-validate")
    if (root / "deployed.txt").exists():
        problems.append("pr-validate: a deploy lefutott")
    return done(ctx, problems)


def _rt_quick_flow_deploy_conditions(ctx):
    """A quick-flow ciklus felismerése a feltétel-táblából (`run-tests.py --deploy-affected`): a diff egy
    `files` mintára esik → `IGEN` (`exit 0`), `config` sor nélkül is; csak kód változik → `NEM`; `files`
    sor nélküli táblánál `NEM`, a tábla nevével; a dev deploy a quick-flow ciklusban a projekt-tábla
    `dev-test` sorával fut (`exit 0`, `dev-deploy` `PASS`)."""
    problems = []
    cyc = "specs/cycle-01_quick-flow_x"
    root = _dd_project(ctx, vcs=True)
    shutil.rmtree(root / "specs" / "cycle-01-x")
    (root / cyc).mkdir(parents=True)
    (root / cyc / "spec-plan.md").write_text("# Spec-terv\n\nx\n", encoding="utf-8")
    conv = root / "conventions.md"
    conv.write_text(conv.read_text().replace("| `config` | `deploy-source` | telepítéskor beadott paraméter |\n", ""),
                    encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "alap")
    git(root, "switch", "-q", "-c", "feature/cycle-01_quick-flow_x")
    (root / "src").mkdir()
    (root / "src" / "a.py").write_text("A = 1\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "kód")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-affected", cyc, cwd=root)
    expect(r, 1, "DEPLOY-AFFECTED: no", "DEPLOY-TRIAL: no", problems=problems, label="csak kód")
    (root / "deploy").mkdir()
    (root / "deploy" / "values.yaml").write_text("a: 1\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "telepítő")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-affected", cyc, cwd=root)
    expect(r, 0, "DEPLOY-AFFECTED: yes", "DEPLOY-TRIAL: yes", "deploy/values.yaml", problems=problems,
           label="files találat, config sor nélkül")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--round-dir", f"{cyc}/test-report/validate/round-01",
               "--dev-deploy", cwd=root)
    expect(r, 0, "VERDICT: PASS", problems=problems, label="dev deploy a quick-flow ciklusban")
    e = _dd_entry(root, f"{cyc}/test-report/validate/round-01")
    if not e or e.get("status") != "PASS" or e.get("passed") != 3:
        problems.append(f"quick-flow dev deploy: a results.json sora: {e}")
    conv.write_text(conv.read_text().replace(COND_FILES_ROW, "| `config` | `env` | x |\n"), encoding="utf-8")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-affected", cyc, cwd=root)
    expect(r, 1, "DEPLOY-AFFECTED: no", "Telepítést érintő változások", "nincs `files` sor", problems=problems,
           label="files sor nélkül")
    return done(ctx, problems)


# ── a telepítés kipróbálásának döntése (`Telepítés kipróbálása a validálásban`) ──

TRIAL_NO = "nem — csak egy kulcs neve változik, a ciklusvég deployja elég"
SANDBOX_HOOK_CALLS = "#!/bin/sh\necho \"$1\" >> sandbox-calls.txt\nexit 0\n"


def _trial_sandbox_project(ctx, trial):
    """Telepítést érintő teljes flow-s ciklus, `ready` próba-cél (`sandbox` mód) kitöltött hookkal,
    amely a hívásait a `sandbox-calls.txt`-be írja."""
    root = _dd_project(ctx, trial=trial, devval="`no — kézzel`", route="—")
    conv = root / "conventions.md"
    conv.write_text(conv.read_text().replace("**Próba-telepítés állapota:** `not-needed — nincs`\n"
                                             "**Próba-telepítés módja:** —\n",
                                             "**Próba-telepítés állapota:** `ready`\n"
                                             "**Próba-telepítés módja:** `sandbox`\n"), encoding="utf-8")
    hook = root / ".alespec-hooks" / "sandbox.sh"
    hook.parent.mkdir(parents=True, exist_ok=True)
    hook.write_text(SANDBOX_HOOK_CALLS, encoding="utf-8")
    hook.chmod(0o755)
    return root


def _sb_entry(root, round_dir=DD_ROUND):
    try:
        res = json.loads((root / round_dir / "results.json").read_text(encoding="utf-8")).get("results", [])
    except (OSError, ValueError):
        return None
    return next((e for e in res if e.get("kategoria") == "sandbox"), None)


def _sb_run(ctx, root, round_dir=DD_ROUND, env=None):
    return script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--sandbox", "--round-dir", round_dir,
                  "--conventions", "conventions.md", "--repo", ".", cwd=root, env=env)


def _rt_trial_no_sandbox(ctx):
    """`Telepítést érint: igen` + `Telepítés kipróbálása a validálásban: nem — …`: a `--sandbox` `exit 0`,
    a hook nem fut, a kimenet és a `results.json` `NOT_RUN` sora a terv döntését nevezi; `igen`-nel a
    hook lefut (`down`, `up`, `smoke`)."""
    problems = []
    root = _trial_sandbox_project(ctx, TRIAL_NO)
    r = _sb_run(ctx, root)
    expect(r, 0, "a terv döntése", "Telepítés kipróbálása a validálásban", problems=problems, label="nem")
    e = _sb_entry(root)
    if not e or e.get("status") != "NOT_RUN" or "a terv döntése" not in (e.get("kimaradas") or ""):
        problems.append(f"nem: a results.json sora: {e}")
    if (root / "sandbox-calls.txt").exists():
        problems.append("nem: a hook lefutott")
    shutil.rmtree(root)
    root = _trial_sandbox_project(ctx, "igen — kipróbáljuk")
    r = _sb_run(ctx, root)
    expect(r, 0, problems=problems, label="igen")
    calls = (root / "sandbox-calls.txt").read_text().split() if (root / "sandbox-calls.txt").exists() else []
    if calls[:3] != ["down", "up", "smoke"]:
        problems.append(f"igen: a hook hívásai: {calls}")
    return done(ctx, problems)


def _rt_trial_ci_runs_sandbox(ctx):
    """A PR köre: `nem` döntés mellett is próba-telepít — a `pr-validate` mappában és `AS_CI_RUN=1`-gyel
    a hook lefut."""
    problems = []
    for label, rd, env in (("pr-validate", "specs/cycle-01-x/test-report/pr-validate/round-01", None),
                           ("AS_CI_RUN", DD_ROUND, {"AS_CI_RUN": "1"})):
        root = _trial_sandbox_project(ctx, TRIAL_NO)
        r = _sb_run(ctx, root, rd, env)
        expect(r, 0, problems=problems, label=label)
        if not (root / "sandbox-calls.txt").exists():
            problems.append(f"{label}: a PR köre nem próba-telepített — {(r.stdout or '')[-300:]}")
        shutil.rmtree(root)
    return done(ctx, problems)


def _rt_trial_no_dev_deploy(ctx):
    """`nem` döntés → a `--dev-deploy --dry-run` `DEV-DEPLOY: skip` a terv döntésével; a lépés `exit 0`,
    `NOT_RUN` a kimaradás okával, deploy nem fut."""
    problems = []
    root = _dd_project(ctx, trial=TRIAL_NO)
    r = _dd_run(ctx, root, DD_ROUND, "--dry-run")
    expect(r, 0, "a terv döntése", problems=problems, label="--dry-run")
    r = _dd_run(ctx, root)
    expect(r, 0, "a terv döntése", problems=problems, label="a lépés")
    e = _dd_entry(root)
    if not e or e.get("status") != "NOT_RUN" or "a terv döntése" not in (e.get("kimaradas") or ""):
        problems.append(f"a results.json sora: {e}")
    if (root / "deployed.txt").exists():
        problems.append("a deploy lefutott")
    return done(ctx, problems)


PS_ROW = "| package-smoke | nehéz | — | `touch smoke-ran.txt` | — | text | — | lokális | validate |\n"


def _ps_project(ctx, affected, trial):
    root = _dd_project(ctx, affected=affected, trial=trial, devval="`no — kézzel`", route="—")
    conv = root / "conventions.md"
    conv.write_text(conv.read_text().replace("**package-smoke:** none — a teszt-projekt nem épít csomagot\n", ""),
                    encoding="utf-8")
    return root


def _rt_trial_no_package_smoke(ctx):
    """`nem` döntés → a tábla-futás a `package-smoke` sort nem indítja: `NOT_RUN`, a `kimaradas` a terv
    döntését nevezi, a parancs nem fut; a `--lint` nem ad PS1-et (a sor nélkül sem). A telepítést nem
    érintő ciklusban (`Telepítést érint: nem`) a projekt-szintű PS1 változatlan: sor nélkül `--lint` PS1."""
    problems = []
    root = _ps_project(ctx, "igen — új kulcs", TRIAL_NO)
    plan = root / "specs" / "cycle-01-x" / "plan.md"
    plan.write_text(plan.read_text() + PS_ROW, encoding="utf-8")
    r = script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--conventions", "conventions.md", "--round-dir",
               DD_ROUND, "--phase", "validate", cwd=root)
    expect(r, 0, "package-smoke", "a terv döntése", problems=problems, label="a tábla-futás")
    try:
        res = json.loads((root / DD_ROUND / "results.json").read_text(encoding="utf-8")).get("results", [])
    except (OSError, ValueError):
        res = []
    e = next((x for x in res if x.get("kategoria") == "package-smoke"), None)
    if not e or e.get("status") != "NOT_RUN" or "a terv döntése" not in (e.get("kimaradas") or ""):
        problems.append(f"a package-smoke sora: {e}")
    if (root / "smoke-ran.txt").exists():
        problems.append("a package-smoke parancsa lefutott")
    plan.write_text(plan.read_text().replace(PS_ROW, ""), encoding="utf-8")
    r = script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--conventions", "conventions.md", "--lint", cwd=root)
    if "PS1" in (r.stdout or "") + (r.stderr or ""):
        problems.append(f"nem döntés: a --lint PS1-et ad — {(r.stdout or '')[-300:]}")
    shutil.rmtree(root)
    root = _ps_project(ctx, "nem — csak kód", "igen — x")
    r = script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--conventions", "conventions.md", "--lint", cwd=root)
    if "PS1" not in (r.stdout or "") + (r.stderr or ""):
        problems.append(f"nem érintett ciklus: a --lint nem ad PS1-et — {(r.stdout or '')[-300:]}")
    return done(ctx, problems)


def _rt_deploy_affected_two_lines(ctx):
    """`--deploy-affected` teljes flow-s ciklusra: két sor (`DEPLOY-AFFECTED`, `DEPLOY-TRIAL`), a kilépő kód a
    döntésé — `igen` + `nem` döntés → `yes` / `no`, `exit 1`; `igen` döntéssel `exit 0`."""
    problems = []
    root = _dd_project(ctx, trial=TRIAL_NO)
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-affected", "specs/cycle-01-x", cwd=root)
    expect(r, 1, "DEPLOY-AFFECTED: yes", "DEPLOY-TRIAL: no — a terv döntése", problems=problems, label="nem döntés")
    shutil.rmtree(root)
    root = _dd_project(ctx)
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-affected", "specs/cycle-01-x", cwd=root)
    expect(r, 0, "DEPLOY-AFFECTED: yes", "DEPLOY-TRIAL: yes", problems=problems, label="igen döntés")
    return done(ctx, problems)


def _rt_quick_flow_missing_field_yes(ctx):
    """Quick-flow: a telepítést érintő diff mellett a `spec-plan.md` mezője nélkül `DEPLOY-TRIAL: yes`
    (`exit 0`); a `nem — …` mezővel `DEPLOY-TRIAL: no` (`exit 1`)."""
    problems = []
    cyc = "specs/cycle-01_quick-flow_x"
    root = _dd_project(ctx, vcs=True)
    shutil.rmtree(root / "specs" / "cycle-01-x")
    (root / cyc).mkdir(parents=True)
    sp = root / cyc / "spec-plan.md"
    sp.write_text("# Spec-terv\n\nx\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "alap")
    git(root, "switch", "-q", "-c", "feature/cycle-01_quick-flow_x")
    (root / "deploy").mkdir()
    (root / "deploy" / "values.yaml").write_text("a: 1\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "telepítő")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-affected", cyc, cwd=root)
    expect(r, 0, "DEPLOY-AFFECTED: yes", "DEPLOY-TRIAL: yes", problems=problems, label="mező nélkül")
    sp.write_text("# Spec-terv\n\n**Telepítés kipróbálása a validálásban:** " + TRIAL_NO + "\n", encoding="utf-8")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-affected", cyc, cwd=root)
    expect(r, 1, "DEPLOY-AFFECTED: yes", "DEPLOY-TRIAL: no", problems=problems, label="nem mező")
    return done(ctx, problems)


def _da1_rules(got):
    return [sorted(x[0] for x in g if x[0] == "DA1") for g in got]


def _ag_da1_trial_missing(ctx):
    """`DA1`: `Telepítést érint: igen` mellett a döntés-mező hiánya és ismeretlen szava Must fix (`03`);
    `igen — …` és `nem — …` mellett nincs `DA1`; `Telepítést érint: nem` mellett a mező nem kell."""
    conv = _da_conv(devval="`no — kézzel`", route="—")
    cases = [_da_case(conv, _da_plan(trial=None), msg=True),
             _da_case(conv, _da_plan(trial="talán — x")),
             _da_case(conv, _da_plan(trial="igen — kipróbáljuk")),
             _da_case(conv, _da_plan(trial=TRIAL_NO)),
             _da_case(conv, _da_plan(affected="nem — csak kód", trial=None))]
    r, got = _ag_probe(ctx, cases)
    want = [["DA1"], ["DA1"], [], [], []]
    if r.returncode != 0 or got is None or _da1_rules(got) != want:
        return done(ctx, [f"DA1 döntés: rc={r.returncode} {got and _da1_rules(got)} (várt {want}) — "
                          f"{(r.stderr or '').strip()[-300:]}"])
    if "Telepítés kipróbálása a validálásban" not in got[0][0][2]:
        return done(ctx, [f"DA1 döntés: az üzenet nem nevezi a mezőt: {got[0]}"])
    return done(ctx, [])


def _ag_da1_trial_no_without_reason(ctx):
    """`DA1`: az indok nélküli `nem` Must fix; az indokolt nem."""
    conv = _da_conv(devval="`no — kézzel`", route="—")
    r, got = _ag_probe(ctx, [_da_case(conv, _da_plan(trial="nem")), _da_case(conv, _da_plan(trial=TRIAL_NO))])
    want = [["DA1"], []]
    if r.returncode != 0 or got is None or _da1_rules(got) != want:
        return done(ctx, [f"DA1 nem indok nélkül: rc={r.returncode} {got and _da1_rules(got)} (várt {want}) — "
                          f"{(r.stderr or '').strip()[-300:]}"])
    return done(ctx, [])


def _ag_da2_da4_off_on_no(ctx):
    """`nem` döntés mellett a `DA2` (a `package-smoke` / `sandbox` sor), a `DA3` (`Smoke-konfiguráció`) és a
    `DA4` (a dev-deploy mezők és a `dev-test` sor) nem él; `igen`-nel ugyanez a terv mindhármat adja."""
    conv = _da_conv(rows="| `config` | `env` | x |\n")
    conv = conv.replace("**package-smoke:** none — a teszt-projekt nem épít csomagot\n", "")
    def rules(g):
        return sorted({x[0] for x in g if x[0] in ("DA2", "DA3", "DA4")})
    cases = [_da_case(conv, _da_plan(trial=TRIAL_NO, devtest=False), da23=True),
             _da_case(conv, _da_plan(trial="igen — kipróbáljuk", devtest=False), da23=True)]
    r, got = _ag_probe(ctx, cases)
    want = [[], ["DA2", "DA3", "DA4"]]
    if r.returncode != 0 or got is None or [rules(g) for g in got] != want:
        return done(ctx, [f"DA2–DA4: rc={r.returncode} {got and [rules(g) for g in got]} (várt {want}) — "
                          f"{(r.stderr or '').strip()[-300:]}"])
    return done(ctx, [])


def _vg_start_trial(ctx, folder, want):
    root = _dd_project(ctx, trial=None)
    plan = root / "specs" / "cycle-01-x" / "plan.md"
    plan.write_text(plan.read_text().replace("**Telepítés kipróbálása a validálásban:** None\n", ""), encoding="utf-8")
    r = script(ctx, "validate-gate-check.py", "specs/cycle-01-x", "--stage", "start", "--folder", folder,
               "--conventions", "conventions.md", cwd=root)
    got = any("Telepítés kipróbálása a validálásban" in line and "✗" in line for line in (r.stdout or "").splitlines())
    problems = [] if got == want else [f"{folder}: a döntés-mező ✗ pontja {got} (várt {want}) — {(r.stdout or '')[-400:]}"]
    if want and "drift-check.py" not in (r.stdout or ""):
        problems.append(f"{folder}: a pótlás útja hiányzik")
    plan.write_text(plan.read_text().replace("**Telepítést érint:** igen — új kulcs\n",
                                             "**Telepítést érint:** igen — új kulcs\n"
                                             "**Telepítés kipróbálása a validálásban:** " + TRIAL_NO + "\n"),
                    encoding="utf-8")
    r = script(ctx, "validate-gate-check.py", "specs/cycle-01-x", "--stage", "start", "--folder", folder,
               "--conventions", "conventions.md", cwd=root)
    if any("Telepítés kipróbálása a validálásban" in line and "✗" in line for line in (r.stdout or "").splitlines()):
        problems.append(f"{folder}: a kitöltött mező mellett is ✗")
    return problems


def _vg_start_trial_missing(ctx):
    """A validálás belépője: `Telepítést érint: igen`, a döntés-mező nélkül → ✗ a pótlás útjával
    (`validate`); a `dev-test` mappában nem; a kitöltött mezővel nem."""
    return done(ctx, _vg_start_trial(ctx, "validate", True) + _vg_start_trial(ctx, "dev-test", False))


def _vg_start_trial_missing_pr_validate_ok(ctx):
    """A PR köre (`pr-validate`): a hiányzó döntés-mező nem állítja meg (ott a tény dönt)."""
    return done(ctx, _vg_start_trial(ctx, "pr-validate", False))


def _vg_expected_no_sandbox_on_no(ctx):
    """A záró kapu a `sandbox` kategóriát a próba-céllal rendelkező, telepítést érintő ciklus teljes körétől
    várja — `igen` döntésnél (a sor hiánya ✗), `nem`-nél nem."""
    problems = []
    for trial, want in (("igen — kipróbáljuk", True), (TRIAL_NO, False)):
        root = _trial_sandbox_project(ctx, trial)
        v = root / "specs" / "cycle-01-x" / "test-report" / "validate"
        (v / "round-01").mkdir(parents=True, exist_ok=True)
        (v / "validation-report.md").write_text(FR_REPORT, encoding="utf-8")
        (v / "round-01" / "results.json").write_text(json.dumps({"results": [{"kategoria": "unit", "status": "PASS"}]}),
                                                      encoding="utf-8")
        r = script(ctx, "validate-gate-check.py", "specs/cycle-01-x", "--stage", "close", "--folder", "validate",
                   "--conventions", "conventions.md", cwd=root)
        missing = any("sandbox" in line and "✗" in line for line in (r.stdout or "").splitlines())
        if missing != want:
            problems.append(f"{trial}: a sandbox hiánya {missing} (várt {want}) — {(r.stdout or '')[-300:]}")
        shutil.rmtree(root)
    return done(ctx, problems)


def _fr_skip_trial_no_refused(ctx):
    """`Telepítést érint: igen` + `nem` döntés: a helyi kör `sandbox` sora `NOT_RUN` (a terv döntése) → a
    `pr-round.py skip` nem hagyja ki a PR körét (`exit 1`, `RUN:`) — a PR köre próbával lefut."""
    root = _fr_repo(ctx, plan="**Telepítést érint:** igen — a deploy/ változik\n"
                              "**Telepítés kipróbálása a validálásban:** " + TRIAL_NO + "\n", trial="needed")
    res = root / FR_CYCLE / "test-report" / "validate" / "round-01" / "results.json"
    data = json.loads(res.read_text(encoding="utf-8"))
    data["results"].append({"kategoria": "sandbox", "status": "NOT_RUN",
                            "kimaradas": "a terv döntése: Telepítés kipróbálása a validálásban: nem — x"})
    _fr_commit(root, res.relative_to(root).as_posix(), json.dumps(data), "a kör eredménye")
    problems = []
    r = script(ctx, "pr-round.py", "skip", FR_CYCLE, "--base", "main", cwd=root)
    expect(r, 1, "RUN:", "NOT_RUN", problems=problems, label="nem döntés")
    return done(ctx, problems)


def _rt_deploy_not_managed(ctx):
    """A Felhasználó esete: a projekt nem kezel telepítést (a dev deploy és a próba-telepítés is
    `not-needed`), a terv `Telepítést érint: igen`, `package-smoke` sor és `Smoke-konfiguráció` nélkül — a
    validálás lintje (PS1) nem követeli (a tervezés kapuja, a DA sem); `needed` próba-telepítés mellett igen."""
    problems = []
    plan = ("# Terv\n\n**Telepítést érint:** igen — új környezeti változó\n"
            "**Telepítés kipróbálása a validálásban:** igen — kipróbáljuk\n\n## Gépi futtatási tábla\n\n"
            "| Kategória | Típus | Előfeltétel | Parancs | Eredmény-fájl | Formátum | Takarítás | Környezet | Fázis |\n"
            "|---|---|---|---|---|---|---|---|---|\n"
            "| unit | gyors | — | `true` | `r.xml` | junit | — | local | validate |\n")
    for trial, want in (("not-needed — nincs", 0), ("needed", 1)):
        root = ctx.workdir / f"dnm-{trial.split()[0]}"
        root.mkdir()
        (root / "conventions.md").write_text(conventions(trial=trial), encoding="utf-8")
        (root / "specs" / "cycle-01-x").mkdir(parents=True)
        (root / "specs" / "cycle-01-x" / "plan.md").write_text(plan, encoding="utf-8")
        r = script(ctx, "run-tests.py", "specs/cycle-01-x/plan.md", "--lint", cwd=root)
        text = (r.stdout or "") + (r.stderr or "")
        if want == 0 and "PS1" in text:
            problems.append(f"{trial}: a PS1 jelez, pedig a projekt nem kezel telepítést — {text[-300:]}")
        if want == 1 and "PS1" not in text:
            problems.append(f"{trial}: a PS1 nem jelez — {text[-300:]}")
    return done(ctx, problems)


# ── run-tests --product-change — a termék-változás döntési pontja ───────────

SUPPORT = ("## Tesztelési segédkód\n\n| Glob | Miért |\n|---|---|\n"
           "| `mocks/**` | a mock szerverek |\n\n")
PC_CYCLE = "specs/cycle-01-x"


def _pc_project(ctx, support=SUPPORT, main="main"):
    """Egy projekt a ciklus ágán: `mocks/a.py`, `src/s.py`, `VERSION`, `pom.xml` a fő ágon."""
    conv = conventions(rest=REST + support)
    if main != "main":
        conv = conv.replace("**Fő branch:** `main`", f"**Fő branch:** `{main}`")
    root = project(ctx, conv, cycle="cycle-01-x",
                   files={"mocks/a.py": "A = 1\n", "src/s.py": "S = 1\n", "VERSION": "1.0.0\n",
                          "pom.xml": "<version>1.0.0</version>\n", f"{PC_CYCLE}/plan.md": "# Terv\n"})
    if main != "main":
        git(root, "branch", "-m", main)
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    return root


def _pc_commit(root, files, msg="ciklus"):
    for rel, text in files.items():
        f = root / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", msg)


def _pc(ctx, root, *extra):
    return script(ctx, "run-tests.py", "--product-change", PC_CYCLE, *extra, cwd=root)


def _pc_bump(root):
    """A ciklusvég léptetése (a `09b` / CI a validálás előtt): `VERSION` + `pom.xml` és a nyom."""
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    (root / "VERSION").write_text("1.1.0\n", encoding="utf-8")
    (root / "pom.xml").write_text("<version>1.1.0</version>\n", encoding="utf-8")
    trace = {"from": "1.0.0", "to": "1.1.0", "step": "MINOR", "changed": ["VERSION", "pom.xml"], "head": head}
    (root / PC_CYCLE / "version-bump.json").write_text(json.dumps(trace), encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: verzió 1.1.0")


def _pc_none(ctx):
    """Szakasz nélküli `conventions.md` (a mai viselkedés): egy `mocks/` változás is termék-változás."""
    problems = []
    root = _pc_project(ctx, support="")
    _pc_commit(root, {"mocks/a.py": "A = 2\n"})
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: yes", "Tesztelési segédkód", problems=problems, label="nincs szakasz")
    return done(ctx, problems)


def _pc_support_only(ctx):
    """Csak `mocks/` változott → `no`, alatta a segédkód-fájl; a munkafa változása is számít."""
    problems = []
    root = _pc_project(ctx)
    _pc_commit(root, {"mocks/a.py": "A = 2\n"})
    (root / "mocks" / "b.py").write_text("B = 1\n", encoding="utf-8")
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: no", "segédkód: `mocks/a.py`", "segédkód: `mocks/b.py`",
           problems=problems, label="csak segédkód")
    return done(ctx, problems)


def _pc_mixed(ctx):
    """Vegyes diff (`mocks/` + `src/`) → `yes`, a termékfájl nevével."""
    problems = []
    root = _pc_project(ctx)
    _pc_commit(root, {"mocks/a.py": "A = 2\n", "src/s.py": "S = 2\n"})
    r = _pc(ctx, root)
    expect(r, 0, "PRODUCT-CHANGE: yes", "`src/s.py`", problems=problems, label="vegyes diff")
    if "segédkód: `mocks/a.py`" in (r.stdout or ""):
        problems.append("vegyes diff: a segédkód-fájllista csak `no`-nál áll")
    return done(ctx, problems)


def _pc_deploy_override(ctx):
    """Egy segédkód-fájl a `## Telepítést érintő változások` `files` mintáján → `yes` (a telepítés felülír)."""
    problems = []
    root = _pc_project(ctx, support=SUPPORT.replace("| `mocks/**` |", "| `deploy/mocks/**` | x |\n| `mocks/**` |"))
    _pc_commit(root, {"deploy/mocks/stub.yaml": "a: 1\n"})
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: yes", "Telepítést érintő változások", "`deploy/mocks/stub.yaml`",
           problems=problems, label="telepítési files találat")
    return done(ctx, problems)


def _pc_base(ctx):
    """A fő ág a `conventions.md`-ből (`trunk`), nem a beégetett `main`: egy elavult `main` ág mellett is a
    `trunk`-hoz mér (`no`); `--base main`-nel a régi ág óta a `src/` is változott (`yes`)."""
    problems = []
    root = _pc_project(ctx, main="trunk")
    git(root, "switch", "-q", "trunk")
    git(root, "branch", "main")
    _pc_commit(root, {"src/s.py": "S = 2\n"}, msg="termék a trunkon")
    git(root, "switch", "-q", "-C", "feature/cycle-01-x")
    _pc_commit(root, {"mocks/a.py": "A = 2\n"})
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: no", "`trunk` óta", problems=problems, label="Fő branch: trunk")
    expect(_pc(ctx, root, "--base", "main"), 0, "PRODUCT-CHANGE: yes", "`src/s.py`", problems=problems,
           label="--base main")
    return done(ctx, problems)


def _pc_bump_only_excluded(ctx):
    """A léptetés módosította a `VERSION`-t és a `pom.xml`-t, a ciklus csak a `mocks/`-ot → `no`."""
    problems = []
    root = _pc_project(ctx)
    _pc_commit(root, {"mocks/a.py": "A = 2\n"})
    _pc_bump(root)
    r = _pc(ctx, root)
    expect(r, 0, "PRODUCT-CHANGE: no", "segédkód: `mocks/a.py`", problems=problems, label="csak léptetés + mocks")
    if "pom.xml" in (r.stdout or "") or "VERSION" in (r.stdout or ""):
        problems.append("csak léptetés: a léptetett fájl a listában")
    return done(ctx, problems)


def _pc_bump_and_cycle_change(ctx):
    """A ciklus a léptetés előtt maga is módosította a `pom.xml`-t → termék marad (`yes`)."""
    problems = []
    root = _pc_project(ctx)
    _pc_commit(root, {"mocks/a.py": "A = 2\n", "pom.xml": "<version>1.0.0</version><dep/>\n"})
    _pc_bump(root)
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: yes", "`pom.xml`", problems=problems, label="saját pom.xml + léptetés")
    return done(ctx, problems)


def _pc_untracked(ctx):
    """`mocks/` módosítva, új, nem követett `src/b.py` → `yes` (a validált kód a nem követett fájlt is tartalmazza)."""
    problems = []
    root = _pc_project(ctx)
    _pc_commit(root, {"mocks/a.py": "A = 2\n"})
    (root / "src" / "b.py").write_text("B = 1\n", encoding="utf-8")
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: yes", "`src/b.py`", problems=problems, label="nem követett termékfájl")
    return done(ctx, problems)


def _pc_readme(ctx):
    """`mocks/` + egy komponens `README.md` (a `08` írja) → `no`: a README nem kód."""
    problems = []
    root = _pc_project(ctx)
    _pc_commit(root, {"mocks/a.py": "A = 2\n", "src/README.md": "# src\n"})
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: no", problems=problems, label="komponens README")
    return done(ctx, problems)


def _pc_conventions_support_only(ctx):
    """A `conventions.md`-ben csak a segédkód-szakasz változott (új sor) + `mocks/` → `no`."""
    problems = []
    root = _pc_project(ctx)
    conv = (root / "conventions.md").read_text(encoding="utf-8")
    _pc_commit(root, {"conventions.md": conv.replace("| `mocks/**` | a mock szerverek |",
                                                     "| `mocks/**` | a mock szerverek |\n| `test-apps/**` | x |"),
                      "mocks/a.py": "A = 2\n", "test-apps/t.py": "T = 1\n"})
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: no", "segédkód: `test-apps/t.py`", problems=problems,
           label="csak a segédkód-szakasz")
    return done(ctx, problems)


def _pc_conventions_other_section(ctx):
    """A `conventions.md` egy másik szakasza (a teszt-futtatás) változott + `mocks/` → `yes`, a szakasz nevével."""
    problems = []
    root = _pc_project(ctx)
    conv = (root / "conventions.md").read_text(encoding="utf-8")
    _pc_commit(root, {"conventions.md": conv.replace("**Teszt-kategóriák:** unit", "**Teszt-kategóriák:** unit, e2e"),
                      "mocks/a.py": "A = 2\n"})
    expect(_pc(ctx, root), 0, "PRODUCT-CHANGE: yes", "`## Teszt-futtatás`", problems=problems,
           label="más szakasz változott")
    return done(ctx, problems)


# ── a segédkód-kör (termék-változás nélküli ciklus: csak a gyors tesztek) ────

SUP_REPORT = "# Validálási riport\n\n## Kör 1 — 2026-10-15 10:00 — segédkód-kör — PASS\n\nzöld\n"
SUP_ROW = "| unit | gyors | — | `python3 -m unittest` | junit.xml | junit | — | lokális | {phase} |\n"


def _sup_plan(rows):
    return ("# Terv\n\n**Telepítést érint:** nem — könyvtár\n\n## Gépi futtatási tábla\n\n" + DT_HEAD
            + "".join(rows))


def _sup_repo(ctx, quick=False, rows=(SUP_ROW.format(phase="validate"),), report=SUP_REPORT, qf_cats="unit",
              conv_table=False):
    """A ciklus ága, amely csak a `mocks/`-ot változtatta, egy zöld segédkód-körrel (a `07` commitjával és —
    teljes flow-ban — a `08` commitjával); a `conventions.md` `## Tesztelési segédkód` táblája `mocks/**`."""
    conv = conventions(rest=REST + SUPPORT)
    if conv_table:
        conv = conv.replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD
                            + SUP_ROW.format(phase="—") + "\n")
    root = project(ctx, conv, cycle="cycle-01-x", branch="feature/cycle-01-x",
                   files={"src/a.py": "A = 1\n", "mocks/m.py": "M = 1\n", "README.md": "# x\n"})
    c = root / FR_CYCLE
    if quick:
        (c / "spec-plan.md").write_text(f"# Spec-terv\n\n**Státusz:** Kész\n\n**Validálási kategóriák:** {qf_cats}\n",
                                        encoding="utf-8")
    else:
        (c / "plan.md").write_text(_sup_plan(rows), encoding="utf-8")
    (root / "mocks" / "m.py").write_text("M = 2\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 06-implement - done")
    sha = git(root, "rev-parse", "HEAD").stdout.strip()
    v = c / "test-report" / "validate"
    (v / "round-01").mkdir(parents=True)
    (v / "validation-report.md").write_text(report, encoding="utf-8")
    (v / "round-01" / "results.json").write_text(json.dumps({"commit": sha, "dirty": False, "results": [
        {"kategoria": "unit", "tipus": "gyors", "status": "PASS"}]}), encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 07-validate")
    if not quick:
        (root / "docs-generated").mkdir()
        (root / "docs-generated" / "system-overview.md").write_text("# x\n", encoding="utf-8")
        (c / "doc-sync-plan.md").write_text("# terv\n", encoding="utf-8")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", "cycle-01: 08-doc-sync")
    return root


def _sup_start(ctx, root):
    return script(ctx, "validate-gate-check.py", FR_CYCLE, "--stage", "start", "--folder", "validate",
                  "--conventions", "conventions.md", cwd=root)


def _sup_close(ctx, root):
    return script(ctx, "validate-gate-check.py", FR_CYCLE, "--stage", "close", "--folder", "validate",
                  "--require-review", "--conventions", "conventions.md", cwd=root)


def _rl_support_round_pass(ctx):
    """`round-log.py open --type support`: a fejlécben `segédkód-kör`; a zöld zárás a riport állapotát
    `PASS`-ra írja (egy zöld gyors kör `folyamatban` maradna), a számlálónak `support` típust ad, és az
    összegzés a segédkód-köröket külön számolja."""
    root = ctx.workdir / "proj"
    rep = "specs/cycle-01-x/test-report/validate/validation-report.md"
    (root / "specs/cycle-01-x/test-report/validate").mkdir(parents=True)
    problems = []
    r = script(ctx, "round-log.py", "open", rep, "--type", "support", "--timestamp", "2026-11-27 10:00", cwd=root)
    expect(r, 0, problems=problems, label="open --type support")
    r = script(ctx, "round-log.py", "close", rep, "--result", "PASS", "--timestamp", "2026-11-27 10:05", cwd=root)
    expect(r, 0, "failure-counter --round-type: support", problems=problems, label="close PASS")
    text = (root / rep).read_text(encoding="utf-8") if (root / rep).is_file() else ""
    for want in ("— segédkód-kör — PASS", "**Jelenlegi státusz:** PASS", "1 segédkód", "Segédkód-kör:"):
        if want not in text:
            problems.append(f"a riportból hiányzik: {want!r} — {text[:400]}")
    return done(ctx, problems)


def _fc_support_round_pass(ctx):
    """`failure-counter.py --result PASS --round-type support`: lezáró PASS (a számláló lezárul), mint a
    zöld teljes kör — nem a gyors kör „még hátra van” sora."""
    c = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x", files={f"{c}/test-report/validate/.keep": ""})
    problems = []
    r = script(ctx, "failure-counter.py", c, "--result", "FAIL", "--round-type", "support", "--failed-item", "unit",
               "--timestamp", "2026-11-27 10:00", cwd=root)
    expect(r, 0, problems=problems, label="bukott segédkód-kör")
    r = script(ctx, "failure-counter.py", c, "--result", "PASS", "--round-type", "segédkód-kör",
               "--timestamp", "2026-11-27 10:10", cwd=root)
    expect(r, 0, "Zöld segédkód-kör", "számláló lezárult", problems=problems, label="zöld segédkód-kör")
    r = script(ctx, "failure-counter.py", c, "--status", cwd=root)
    expect(r, 0, "segédkód-kör", problems=problems, label="--status")
    return done(ctx, problems)


def _pcl_support_round(ctx):
    """A szinkron átadása: a `validate/` utolsó köre zöld segédkód-kör → a ciklus validált
    (`/as-validate`), nem újraelemzés."""
    problems = []
    root = _sup_repo(ctx)
    (root / FR_CYCLE / "analyze").mkdir(exist_ok=True)
    (root / FR_CYCLE / "analyze" / "analyze-report.md").write_text("# Analízis\n\n**Státusz:** PASS\n",
                                                                  encoding="utf-8")
    r = script(ctx, "phase-close.py", "--phase", "synchronize-cycle", "--result", "pass", "--cycle", FR_CYCLE,
               cwd=root)
    expect(r, 0, "/as-validate input: @specs/cycle-01-x", problems=problems, label="segédkód-kör")
    if "/as-analyze" in (r.stdout or ""):
        problems.append("a zöld segédkód-körös ciklus újraelemzésre ment")
    return done(ctx, problems)


def _fr_fresh_support_round(ctx):
    """`pr-round.py fresh`: a zöld segédkód-kör elfogad, ha most sincs termék-változás (`exit 0`); egy
    utólagos `src/` változás után a segédkód-kör nem érvényes — a validálás parancsa, az okkal."""
    problems = []
    root = _sup_repo(ctx)
    expect(_fr(ctx, root), 0, "OK:", problems=problems, label="segédkód-kör, nincs termék-változás")
    _fr_commit(root, "src/a.py", "A = 9\n", "kézi javítás")
    expect(_fr(ctx, root), 1, "segédkód-kör", "termék-változás", "/as-validate input: @specs/cycle-01-x",
           problems=problems, label="utólagos termék-változás")
    return done(ctx, problems)


def _fr_skip_support_round(ctx):
    """`pr-round.py skip`: a zöld segédkód-kör a PR körének kihagyását is adja (`SKIP:`), ha most sincs
    termék-változás; termék-változás után `RUN:` az okkal."""
    problems = []
    root = _sup_repo(ctx)
    skip = lambda: script(ctx, "pr-round.py", "skip", FR_CYCLE, "--base", "main", cwd=root)  # noqa: E731
    expect(skip(), 0, "SKIP:", problems=problems, label="segédkód-kör")
    _fr_commit(root, "src/a.py", "A = 9\n", "termék")
    expect(skip(), 1, "RUN:", "segédkód-kör", problems=problems, label="termék-változás után")
    return done(ctx, problems)


def _vg_support_round_pass(ctx):
    """A belépő `PRODUCT-CHANGE: no` + `QUICK-CATEGORY: yes` sora (a terv `validate` fázisú `gyors` sora);
    a záró kapu a zöld segédkód-kört újraméréssel elfogadja: nincs „nem teljes kör” hiba, a RUN1 és a
    DoD-pipák ellenőrzése kimondva kimarad."""
    problems = []
    root = _sup_repo(ctx)
    (root / FR_CYCLE / "spec.md").write_text("# Spec\n\n## Definition of done\n\n- [ ] DoD-01 x\n",
                                             encoding="utf-8")
    r = _sup_start(ctx, root)
    expect(r, r.returncode, "PRODUCT-CHANGE: no", "QUICK-CATEGORY: yes", problems=problems, label="belépő")
    r = _sup_close(ctx, root)
    out = r.stdout or ""
    for want in ("segédkód-kör, és a ciklusban most sincs termék-változás", "a RUN1 join kimarad",
                 "DoD-pipák ellenőrzése kimarad"):
        if want not in out:
            problems.append(f"záró kapu: hiányzik {want!r} — {out[-500:]}")
    for bad in ("nem teljes kör", "most termék-változás van", "DoD-01"):
        if any(bad in l and "✗" in l for l in out.splitlines()):
            problems.append(f"záró kapu: hamis hiba {bad!r} — {out[-500:]}")
    return done(ctx, problems)


def _vg_support_round_product_since(ctx):
    """A segédkód-kör után termék-változás jött (`src/`): a belépő `PRODUCT-CHANGE: yes`, a záró kapu bukik
    (a segédkód-kör nem érvényes)."""
    problems = []
    root = _sup_repo(ctx)
    _fr_commit(root, "src/a.py", "A = 9\n", "termék")
    r = _sup_start(ctx, root)
    expect(r, r.returncode, "PRODUCT-CHANGE: yes", "`src/a.py`", problems=problems, label="belépő")
    if "QUICK-CATEGORY" in (r.stdout or ""):
        problems.append("termék-változásnál QUICK-CATEGORY sor áll")
    r = _sup_close(ctx, root)
    expect(r, 1, "most termék-változás van", problems=problems, label="záró kapu")
    return done(ctx, problems)


def _vg_support_no_quick_category(ctx):
    """Segédkód-ciklus, a terv gépi táblájában csak `nehéz` sor: `QUICK-CATEGORY: no` (a teljes kör fut)."""
    problems = []
    row = SUP_ROW.format(phase="validate").replace("| unit | gyors |", "| e2e | nehéz |")
    root = _sup_repo(ctx, rows=(row,))
    r = _sup_start(ctx, root)
    expect(r, r.returncode, "PRODUCT-CHANGE: no", "QUICK-CATEGORY: no", problems=problems, label="nincs gyors sor")
    return done(ctx, problems)


def _vg_support_quick_dev_test_only(ctx):
    """A terv egyetlen `gyors` sora `dev-test` fázisú: a `07` gyors lépése nem futtatná — `QUICK-CATEGORY: no`."""
    problems = []
    root = _sup_repo(ctx, rows=(SUP_ROW.format(phase="dev-test"),
                                SUP_ROW.format(phase="validate").replace("| unit | gyors |", "| e2e | nehéz |")))
    r = _sup_start(ctx, root)
    expect(r, r.returncode, "PRODUCT-CHANGE: no", "QUICK-CATEGORY: no", problems=problems, label="csak dev-test gyors")
    return done(ctx, problems)


def _vg_support_qf_no_categories(ctx):
    """Quick-flow, `Validálási kategóriák: nincs` → `QUICK-CATEGORY: no`; `unit` (a `conventions.md`
    táblájában `gyors`) → `yes`."""
    problems = []
    root = _sup_repo(ctx, quick=True, qf_cats="nincs")
    r = _sup_start(ctx, root)
    expect(r, r.returncode, "PRODUCT-CHANGE: no", "QUICK-CATEGORY: no", problems=problems, label="nincs")
    shutil.rmtree(root)
    root = _sup_repo(ctx, quick=True, qf_cats="unit", conv_table=True)
    r = _sup_start(ctx, root)
    expect(r, r.returncode, "QUICK-CATEGORY: yes", problems=problems, label="unit")
    return done(ctx, problems)


# ── a ciklusvég léptetés nélkül (`VERSION_STEP=NONE`) ────────────────────────

def _vb_no_product_change(ctx):
    """Segédkód-ciklus (csak `mocks/`): a `--dry-run` `VERSION_STEP=NONE`, `VERSION_NEXT` = `VERSION_FROM`; a
    léptetés a `VERSION`-hez nem nyúl, a nyom `step: NONE`, a `CHANGED` csak a nyom; a `--restore` üres művelet;
    egy `src/` változás után `MINOR`."""
    problems = []
    root = _pc_project(ctx)
    _pc_commit(root, {"mocks/a.py": "A = 2\n"})
    vb = lambda *a: script(ctx, "version-bump.py", PC_CYCLE, *a, cwd=root)  # noqa: E731
    expect(vb("--dry-run"), 0, "VERSION_STEP=NONE", "VERSION_NEXT=1.0.0", "nincs léptetés", problems=problems,
           label="--dry-run")
    r = vb()
    expect(r, 0, "VERSION_STEP=NONE", f"CHANGED\t{PC_CYCLE}/version-bump.json", problems=problems, label="léptetés")
    changed = [l for l in (r.stdout or "").splitlines() if l.startswith("CHANGED")]
    if len(changed) != 1:
        problems.append(f"a CHANGED sorok: {changed}")
    if (root / "VERSION").read_text().strip() != "1.0.0":
        problems.append("a VERSION megváltozott")
    trace = root / PC_CYCLE / "version-bump.json"
    if not trace.is_file() or json.loads(trace.read_text()).get("step") != "NONE":
        problems.append("a nyom nem `step: NONE`")
    expect(vb("--restore"), 0, "léptetés nélküli nyom", problems=problems, label="--restore")
    if trace.exists() or (root / "VERSION").read_text().strip() != "1.0.0":
        problems.append("--restore: a nyom megmaradt, vagy a VERSION változott")
    _pc_commit(root, {"src/s.py": "S = 2\n"})
    expect(vb("--dry-run"), 0, "VERSION_STEP=MINOR", "VERSION_NEXT=1.1.0", problems=problems, label="termék-változás")
    return done(ctx, problems)


def _cs_no_bump(ctx):
    """`cycle-status.py`: a segédkód-ciklus Verzió-sora „nincs léptetés — nincs termék-változás”."""
    problems = []
    root = _pc_project(ctx)
    (root / "specs" / "roadmap.md").write_text("# Roadmap\n\n## Cycle 01 — x\n\n- x\n", encoding="utf-8")
    _pc_commit(root, {"mocks/a.py": "A = 2\n"})
    r = script(ctx, "cycle-status.py", PC_CYCLE, cwd=root)
    if r.returncode not in (0, 1) or "nincs léptetés — nincs termék-változás" not in (r.stdout or ""):
        problems.append(f"rc={r.returncode} — {(r.stdout + r.stderr)[-400:]}")
    return done(ctx, problems)


def _ci_ce4b_none(ctx):
    """A CI `CE4/b` (`ce4b_version_bump`, a CI-belépőből kivágva) segédkód-ciklusban: a naplósor (nincs
    verzió-léptetés), `exit 0`, a `VERSION` érintetlen, a `VERSION_PATHS` csak a nyom."""
    problems = []
    conv = conventions(rest=REST + SUPPORT)
    root = project(ctx, conv, cycle="cycle-01-x", remote=True, branch="feature/cycle-01-x",
                   files={"mocks/a.py": "A = 1\n", "VERSION": "1.0.0\n", f"{PC_CYCLE}/plan.md": "# Terv\n"})
    _pc_commit(root, {"mocks/a.py": "A = 2\n"})
    src = (ROOT / "prompts" / "ci" / "ci-run-review-merge.sh").read_text(encoding="utf-8")
    m = re.search(r"^ce4b_version_bump\(\) \{.*?^\}$", src, re.M | re.S)
    if not m:
        problems.append("a `ce4b_version_bump` függvény nincs a CI-belépőben")
        return done(ctx, problems)
    harness = ctx.workdir / "ce4b.sh"
    harness.write_text("log() { printf '%s\\n' \"$*\"; }\nstep() { printf '── %s\\n' \"$*\"; }\n"
                       "ui_text() { printf '%s' \"$2\"; }\nce_fail() { echo \"CE_FAIL $1 $2\"; exit \"$1\"; }\n"
                       + m.group(0) + "\nce4b_version_bump\nprintf 'VP %s\\n' \"${VERSION_PATHS[@]}\"\n",
                       encoding="utf-8")
    env = dict(os.environ, **GIT_ENV, CYCLE=PC_CYCLE, BASE="main", CONVENTIONS="conventions.md",
               SCRIPT_DIR=str(SCRIPTS), PYTHON_BIN=sys.executable)
    r = ctx.run(["bash", str(harness)], cwd=root, env=env, stdin_devnull=True, timeout=60)
    expect(r, 0, "nincs verzió-léptetés", f"VP {PC_CYCLE}/version-bump.json", problems=problems, label="CE4/b NONE")
    vps = [l for l in (r.stdout or "").splitlines() if l.startswith("VP ")]
    if len(vps) != 1 or (root / "VERSION").read_text().strip() != "1.0.0":
        problems.append(f"a VERSION_PATHS: {vps}, a VERSION: {(root / 'VERSION').read_text().strip()}")
    return done(ctx, problems)


# ── docs-tree-check DG13 — az oldaltáblák sorrendje ───────────────────────────

def _dg_tree(root, order_en, order_hu, root_en=None, root_hu=None):
    """Egy eldobható doksi-fa: `docs/{en,hu}` három oldallal, oldalindex és nyitólap egy csoportsorral és egy
    link nélküli sorral; a sorrendek oldalnév-listák."""
    for lang, order, rorder in (("en", order_en, root_en or order_en), ("hu", order_hu, root_hu or order_hu)):
        d = root / "docs" / lang
        d.mkdir(parents=True, exist_ok=True)
        for n in "abc":
            (d / f"{n}.md").write_text(f"# {n}\n\nx\n", encoding="utf-8")
        rows = "".join(f"| [{n.upper()}]({n}.md) | x |\n" for n in order)
        (d / "README.md").write_text("# Index\n\n| page | what |\n|---|---|\n| **G** | |\n"
                                     "| *(in the project)* `x/` | link nélkül |\n" + rows, encoding="utf-8")
        rrows = "".join(f"| [{n.upper()}](docs/{lang}/{n}.md) | x |\n" for n in rorder)
        page = "README.md" if lang == "en" else "README-HU.md"
        (root / page).write_text(f"# R\n\nLásd [docs](docs/{lang}/README.md).\n\n## Docs\n\n| page | what |\n"
                                 "|---|---|\n| **G** | |\n" + rrows, encoding="utf-8")


def _dg_index_order(ctx):
    """`docs-tree-check.py --root` egy eldobható fán: egyező sorrend → nincs `DG13` (a csoportsor és a link
    nélküli sor nem számít); a nyitólap ≢ az oldalindex → `DG13`; az en ≢ a hu oldalindex → `DG13`."""
    problems = []

    def dg13(order_en, order_hu, root_en=None, root_hu=None):
        root = ctx.workdir / f"tree-{len(list(ctx.workdir.iterdir()))}"
        _dg_tree(root, order_en, order_hu, root_en, root_hu)
        r = script(ctx, "docs-tree-check.py", "--root", str(root), cwd=root)
        return [l.strip() for l in (r.stdout or "").splitlines() if "[DG13]" in l]

    if dg13("abc", "abc"):
        problems.append(f"egyező fa: DG13 sor: {dg13('abc', 'abc')}")
    lines = dg13("abc", "abc", root_hu="bac")
    if not any("README-HU.md" in l and "sorrendje eltér" in l for l in lines):
        problems.append(f"nyitólap ≢ oldalindex: nincs DG13 — {lines}")
    lines = dg13("abc", "acb", root_hu="acb")
    if not any("docs/hu/README.md" in l and "oldalindex sorrendje eltér" in l for l in lines):
        problems.append(f"en ≢ hu: nincs DG13 — {lines}")
    return done(ctx, problems)


def _dg_point_reference(ctx):
    """E13 — `DG14`: a valódi `docs/` fa másolatán (a `plugin_loader.py`-val) nincs `DG14`; egy
    kitörölt pont-sor (`before_tasks`) és egy kiürített mappa-cella (`after_tasks`) `DG14`-hibát ad, a
    katalóguson kívüli név is."""
    import shutil
    problems = []
    root = ctx.workdir / "dg14"
    (root / "prompts" / "scripts").mkdir(parents=True)
    shutil.copytree(ROOT / "docs", root / "docs")
    for name in ("README.md", "README-HU.md"):
        shutil.copyfile(ROOT / name, root / name)
    shutil.copyfile(SCRIPTS / "plugin_loader.py", root / "prompts" / "scripts" / "plugin_loader.py")

    def dg14():
        r = script(ctx, "docs-tree-check.py", "--root", str(root), cwd=root)
        return [l.strip() for l in (r.stdout or "").splitlines() if "[DG14]" in l]

    if dg14():
        problems.append(f"a valódi fa másolatán DG14: {dg14()}")
    for lang in ("hu", "en"):
        p = root / "docs" / lang / "plugins.md"
        text = p.read_text(encoding="utf-8")
        text = re.sub(r"^\| `before_tasks` \|.*\n", "", text, count=1, flags=re.M)
        text = re.sub(r"(^\| `after_tasks` \|(?:[^|]*\|){5})[^|]*\|", r"\1 — |", text, count=1, flags=re.M)
        text = text.replace("| `after_merge` |", "| `after_mergee` |", 1)
        p.write_text(text, encoding="utf-8")
    lines = dg14()
    for lang in ("hu", "en"):
        mine = [l for l in lines if f"docs/{lang}/plugins.md" in l]
        if not any("hiányzik: before_tasks" in l for l in mine) or not any("after_tasks" in l and "üres" in l for l in mine) \
                or not any("katalóguson kívüli név: after_mergee" in l for l in mine):
            problems.append(f"{lang}: a hibás pont-referencia DG14 sorai: {mine}")
    return done(ctx, problems)


DD_DT_ROUND = "specs/cycle-01-x/test-report/dev-test/round-01"


def _dd_dev_test_folder(ctx):
    """A ciklusvég javító hurka (`dev-test` kör-mappa): a lépés `ready` deploy mellett mindig fut —
    a projekt `no — <indok>`-a és a terv `Telepítést érint: nem`-je mellett is —, a léptetett
    verzióval (`--version`); a `--dry-run` sem kér megerősítést (`igen`); a bukott dev-teszt `exit 1`,
    a kísérlet-blokk `FAIL`, visszaállítás nincs."""
    problems = []
    root = _dd_project(ctx, devval="`no — kézzel teszteljük`", route="—", affected="nem — csak kód")
    r = _dd_run(ctx, root, DD_DT_ROUND, "--version", "1.2.4", "--dry-run")
    expect(r, 0, "DEV-DEPLOY: igen", "1.2.4", problems=problems, label="dev-test --dry-run")
    r = _dd_run(ctx, root, DD_DT_ROUND, "--version", "1.2.4")
    expect(r, 0, "VERDICT: PASS", problems=problems, label="dev-test mappa, no szekció")
    if (root / "deployed.txt").read_text().strip() != "1.2.4":
        problems.append("dev-test mappa: nem a léptetett verzió települt")
    shutil.rmtree(root)
    root = _dd_project(ctx, tests=1)
    r = _dd_run(ctx, root, DD_DT_ROUND, "--version", "1.2.4")
    expect(r, 1, "VERDICT: FAIL", problems=problems, label="dev-test mappa, bukott dev-teszt")
    text = _dtr_text(root)
    if "**Eredmény:** `FAIL`" not in text or "## Kísérlet 1" not in text:
        problems.append("bukott: a kísérlet-blokk nem FAIL")
    if (root / DTR_DIR / "rollback.log").exists() or (root / DD_DT_ROUND / "dev-deploy" / "rollback.log").exists():
        problems.append("bukott: visszaállítás futott a hurok közben")
    return done(ctx, problems)


def _dd_attempt_block(ctx):
    """A hurok dev deployja új `## Kísérlet N` blokkot nyit a `dev-test-report.md`-ben (a ciklusvég bukott
    első kísérlete után a 2.-at), az eredményt a mappa gyökerébe is írja (`results.json`, `deploy.log`), a
    kör `dev-deploy.md`-je a blokkra mutat; a zöld blokk után a ciklusvég riport-kapuja
    (`report-gate-check.py --report-subdir test-report/dev-test`) és a `--deploy-success` zöld."""
    problems = []
    root = _dd_project(ctx, tests=1)
    table = ("| Teszt-kategória | Futtatási kategóriák | Eszköz | Riport-generáló parancs | Artefaktum a kör-mappában |\n"
             "|---|---|---|---|---|\n| E2E | e2e-remote | t.py | `python3 t.py` | `dev-test-report.md` |\n\n")
    conv = root / "conventions.md"
    conv.write_text(conv.read_text().replace("## Teszt-riportolás\n\nnincs előírás\n\n", RG_HEAD + table), encoding="utf-8")
    expect(_dtr_attempt(ctx, root), 0, "Kísérlet 1", problems=problems, label="a ciklusvég első kísérlete")
    expect(_dtr_run(ctx, root), 1, problems=problems, label="az első kísérlet bukik")
    (root / "t.py").write_text("print('3 passed')\nraise SystemExit(0)\n", encoding="utf-8")
    r = _dd_run(ctx, root, DD_DT_ROUND, "--version", "1.2.4")
    expect(r, 0, "VERDICT: PASS", problems=problems, label="a hurok dev deployja")
    text = _dtr_text(root)
    blocks = _dtr_blocks(text)
    if len(blocks) != 2 or "**Eredmény:** `PASS`" not in text or "**Kísérletek:** 2" not in text:
        problems.append(f"a hurok blokkja: {len(blocks)} blokk, a fejléc: {text[:300]!r}")
    for name in ("results.json", "deploy.log"):
        if not (root / DTR_DIR / name).is_file():
            problems.append(f"a mappa gyökeréből hiányzik: {name}")
    md = (root / DD_DT_ROUND / "dev-deploy" / "dev-deploy.md").read_text(encoding="utf-8")
    if "2. kísérlet-blokkjában" not in md or "dev-test-report.md" not in md:
        problems.append("a dev-deploy.md nem mutat a kísérlet-blokkra")
    r = script(ctx, "report-gate-check.py", "conventions.md", "specs/cycle-01-x", "--report-subdir",
               "test-report/dev-test", cwd=root)
    expect(r, 0, problems=problems, label="a ciklusvég riport-kapuja")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-success", "1.2.4", cwd=root)
    expect(r, 0, "DEPLOY_LAST_SUCCESS", problems=problems, label="--deploy-success")
    return done(ctx, problems)


def _dd_deploy_failure_no_rollback(ctx):
    """`--deploy-failure --no-rollback` (a hurok előtt): a diagnosztika lefut, visszaállítás nincs, a blokkba
    a „visszaállítás a hurok megállásakor” sor, a fejléc `FAIL`, `exit 0`; a kapcsoló nélkül (a
    megálláskor) a visszaállítás lefut."""
    problems = []
    root = _dd_project(ctx, tests=1)
    (root / "t.py").write_text("print('2 passed, 1 failed')\nraise SystemExit(1)\n", encoding="utf-8")
    _dtr_attempt(ctx, root)
    _dtr_run(ctx, root)
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-failure", DTR_DIR, "--no-rollback",
               cwd=root)
    expect(r, 0, "megállásakor", problems=problems, label="--no-rollback")
    if (root / DTR_DIR / "rollback.log").exists() or not (root / DTR_DIR / "diagnostics.log").is_file():
        problems.append("--no-rollback: visszaállítás futott, vagy nincs diagnosztika")
    if "**Eredmény:** `FAIL`" not in _dtr_text(root):
        problems.append("--no-rollback: a fejléc nem FAIL")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-failure", DTR_DIR, cwd=root)
    expect(r, 0, problems=problems, label="a megállás visszaállítása")
    if not (root / DTR_DIR / "rollback.log").is_file():
        problems.append("a megálláskor nincs rollback.log")
    return done(ctx, problems)


def _vg_diff_deploy_drift(ctx):
    """A `07` belépője a diffből újramér: a ciklus ága egy `files` mintára eső fájlt változtat
    (`deploy/values.yaml`), a terv `Telepítést érint: nem` → a `--stage start` megáll a drift útjával
    (`--can-open-drift`, `drift-check.py`); `igen` mellett és a `dev-test` mappában nincs ilyen sor."""
    problems = []
    root = _dd_project(ctx, affected="nem — csak kód", vcs=True)
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    (root / "deploy").mkdir()
    (root / "deploy" / "values.yaml").write_text("a: 1\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "x")
    r = script(ctx, "validate-gate-check.py", "specs/cycle-01-x", "--stage", "start", "--folder", "validate",
               "--conventions", "conventions.md", cwd=root)
    expect(r, 1, "deploy/values.yaml", "Telepítést érint", "--can-open-drift", "drift-check.py", problems=problems,
           label="nem + a diff a mintára esik")
    r = script(ctx, "validate-gate-check.py", "specs/cycle-01-x", "--stage", "start", "--folder", "dev-test",
               "--conventions", "conventions.md", cwd=root)
    if "drift-check.py" in (r.stdout or ""):
        problems.append("dev-test mappa: a drift sora megjelent")
    plan = root / "specs" / "cycle-01-x" / "plan.md"
    plan.write_text(plan.read_text().replace("nem — csak kód", "igen — a telepítési sablon"), encoding="utf-8")
    r = script(ctx, "validate-gate-check.py", "specs/cycle-01-x", "--stage", "start", "--folder", "validate",
               "--conventions", "conventions.md", cwd=root)
    if "drift-check.py" in (r.stdout or ""):
        problems.append("igen: a drift sora megjelent")
    return done(ctx, problems)


def _vg_dev_deploy_expected(ctx):
    """A záró kapu (`--stage close`) a telepítő ciklus teljes körétől a `dev-deploy` sort is kéri
    (a `--dev-deploy` döntése szerint): nélküle a kategória hiányzik; a sorral (kimaradással is) nem;
    `no — <indok>` mellett nem várja."""
    problems = []
    for devval, route, entries, want in (
            ("`yes`", "`all`", [{"kategoria": "unit", "status": "PASS"}], True),
            ("`yes`", "`all`", [{"kategoria": "unit", "status": "PASS"},
                                {"kategoria": "dev-deploy", "status": "PASS"}], False),
            ("`no — kézzel`", "—", [{"kategoria": "unit", "status": "PASS"}], False)):
        root = _dd_project(ctx, devval=devval, route=route)
        v = root / "specs" / "cycle-01-x" / "test-report" / "validate"
        (v / "round-01").mkdir(parents=True)
        (v / "validation-report.md").write_text(FR_REPORT, encoding="utf-8")
        (v / "round-01" / "results.json").write_text(json.dumps({"results": entries}), encoding="utf-8")
        r = script(ctx, "validate-gate-check.py", "specs/cycle-01-x", "--stage", "close", "--folder", "validate",
                   "--conventions", "conventions.md", cwd=root)
        missing = any("dev-deploy" in line and "✗" in line for line in (r.stdout or "").splitlines())
        if missing != want:
            problems.append(f"{devval} / {[e['kategoria'] for e in entries]}: a dev-deploy hiánya {missing} (várt {want})"
                            f" — {(r.stdout or '')[-300:]}")
        shutil.rmtree(root)
    return done(ctx, problems)


def _dtr_attempts(ctx):
    """A dev-teszt riportja: blokk nélkül a `--phase dev-test`, a `--deploy-skip` és a
    `--deploy-failure` `exit 2` a kapcsoló nevével; a `--dev-test-attempt` után a bukott dev-teszt
    (4 passed / 1 failed) a Dev-teszt szakaszban, a bukott tétellel, a fejléc `FAIL`; a
    `--deploy-failure` a Visszaállítás sorát írja; a második kísérlet új blokk, az első bájtra
    változatlan, a fejléc `PASS`, a kísérletek száma 2; egy health-check-bukás (a dev-teszt nem fut)
    után a `--deploy-failure` a harmadik blokkba ír, a fejléc `FAIL`."""
    problems = []
    root = _dtr_project(ctx)
    for label, r in (("--phase dev-test", _dtr_run(ctx, root)),
                     ("--deploy-skip", script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-skip",
                                              "ok", "--deploy-dir", DTR_DIR, cwd=root)),
                     ("--deploy-failure", script(ctx, "run-tests.py", "--conventions", "conventions.md",
                                                 "--deploy-failure", DTR_DIR, cwd=root))):
        expect(r, 2, label, "--dev-test-attempt", problems=problems, label=f"blokk nélkül: {label}")
    expect(_dtr_attempt(ctx, root), 0, "Kísérlet 1", problems=problems, label="az első kísérlet")
    expect(_dtr_run(ctx, root), 1, problems=problems, label="bukott dev-teszt")
    text = _dtr_text(root)
    for needle in ("# Dev-teszt riport — cycle-01-x", "**Eredmény:** `FAIL`", "**Kísérletek:** 1",
                   "## Kísérlet 1 — ", " — FAIL", "### Dev-teszt", "`e2e-remote` (remote (dev01)) — 4 passed / 1 failed",
                   "Kilépő kód: `1`", "[`results.json`](results.json)"):
        if needle not in text:
            problems.append(f"bukott dev-teszt: hiányzik a riportból: {needle!r}")
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-failure", DTR_DIR, cwd=root)
    expect(r, 0, problems=problems, label="a visszaállítás")
    text = _dtr_text(root)
    if "### Visszaállítás" not in text or "[`rollback.log`](rollback.log)" not in text:
        problems.append("a --deploy-failure után nincs Visszaállítás sor")
    first = _dtr_blocks(text)[0]
    _dtr_tests(root, 0, "5 passed")
    expect(_dtr_attempt(ctx, root), 0, "Kísérlet 2", problems=problems, label="a második kísérlet")
    expect(_dtr_run(ctx, root), 0, problems=problems, label="zöld dev-teszt")
    text = _dtr_text(root)
    blocks = _dtr_blocks(text)
    if len(blocks) != 2 or blocks[0].rstrip("\n") != first.rstrip("\n"):
        problems.append("a második kísérlet után az első blokk megváltozott (vagy nincs két blokk)")
    if "**Eredmény:** `PASS`" not in text or "**Kísérletek:** 2" not in text or "5 passed / 0 failed" not in blocks[-1]:
        problems.append("a második kísérlet: a fejléc nem PASS / 2, vagy a szakasz nem a zöld futásé")
    expect(_dtr_attempt(ctx, root), 0, "Kísérlet 3", problems=problems, label="a harmadik kísérlet")
    expect(script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-failure", DTR_DIR, cwd=root), 0,
           problems=problems, label="health-check-bukás")
    text = _dtr_text(root)
    blocks = _dtr_blocks(text)
    if "**Eredmény:** `FAIL`" not in text or "### Visszaállítás" not in blocks[-1] or not blocks[-1].split("\n")[0].endswith("FAIL"):
        problems.append("health-check-bukás: a fejléc nem FAIL, vagy a harmadik blokkban nincs Visszaállítás")
    return done(ctx, problems)


def _dtr_exit_codes(ctx):
    """A Dev-teszt szakasz a nem futó dev-tesztre: `exit 3` (lokális kategória) → a kilépő kód és a
    hiba sora, darabszám nélkül; a helyben javított újrafutás ugyanabba a blokkba írja a szakaszt,
    felülírva a hibasort; a quick-flow `Dev-teszt kategóriák: nincs — <indok>` mezője mellett
    (`--only` nélkül) „nincs mit futtatni” — a projekt-tábla állandó `dev-test` sora sem fut —, egy
    sor a terv okával, a fejléc `kihagyva`."""
    problems = []
    root = _dtr_project(ctx, 0, "3 passed")
    conv = root / "conventions.md"
    good = conv.read_text(encoding="utf-8")
    conv.write_text(good.replace("| remote (dev01) | dev-test |", "| lokális | dev-test |"), encoding="utf-8")
    _dtr_attempt(ctx, root)
    expect(_dtr_run(ctx, root), 3, problems=problems, label="lokális kategória")
    text = _dtr_text(root)
    if "Kilépő kód: `3` — " not in text or "passed /" in text:
        problems.append("exit 3: a szakaszban nincs kilépő kód és hibasor, vagy darabszám áll benne")
    conv.write_text(good, encoding="utf-8")
    expect(_dtr_run(ctx, root), 0, problems=problems, label="a javítás utáni újrafutás")
    blocks = _dtr_blocks(_dtr_text(root))
    if len(blocks) != 1 or blocks[0].count("### Dev-teszt") != 1 or "Kilépő kód: `3`" in blocks[0]:
        problems.append("az újrafutás nem ugyanabba a blokkba írt, vagy a hibasor megmaradt")
    shutil.rmtree(root)
    root = project(ctx, _dt_conv(_dt_row("unit", "lokális", "validate")
                                 + "| e2e-remote | nehéz | — | `python3 -c \"raise SystemExit(1)\"` | — | text | — "
                                   "| remote (dev01) | dev-test |\n"), vcs=False, cycle="cycle-01-x")
    (root / "specs" / "cycle-01-x" / "spec-plan.md").write_text(
        "# Spec\n\n**Dev-teszt kategóriák:** nincs — a ciklus csak egy könyvtár\n", encoding="utf-8")
    _dtr_attempt(ctx, root)
    expect(_dtr_run(ctx, root), 0, problems=problems, label="nincs mit futtatni")
    text = _dtr_text(root)
    if "a ciklus csak egy könyvtár" not in text or "**Eredmény:** `kihagyva`" not in text:
        problems.append("nincs mit futtatni: nincs a terv oka, vagy a fejléc nem kihagyva")
    return done(ctx, problems)


def _dtr_deploy_skip_gate(ctx):
    """A deploy kihagyása: a `--deploy-skip` sora a legutolsó kísérlet-blokkba kerül; a riport-kapu
    (`--report-subdir test-report/dev-test`) a kihagyást felismeri; egy mellette álló régi
    `deploy-log.md` (benne egy kihagyás-jelölő ok nélkül) nem bukat, és nem olvasódik."""
    problems = []
    root = _rg_project(ctx)
    _rg_round(root, "dev-test", {"rest-e2e-remote": "PASS", "unit": "NOT_RUN"},
              {"e2e-report.html": "<html>dev 1</html>",
               "deploy-log.md": "# régi\n\n| x | y <!-- deploy-skip --> |\n"})
    r = _rg(ctx, root, "dev-test")
    expect(r, 0, problems=problems, label="csak a régi fájl")
    if "a deploy kimaradt" in (r.stdout or ""):
        problems.append("a kapu a régi fájlból olvasta a kihagyást")
    _dtr_attempt(ctx, root)
    r = script(ctx, "run-tests.py", "--conventions", "conventions.md", "--deploy-skip", "a ciklus maga telepít",
               "--deploy-dir", DTR_DIR, cwd=root)
    expect(r, 0, problems=problems, label="--deploy-skip")
    blocks = _dtr_blocks(_dtr_text(root))
    if not blocks or "<!-- deploy-skip -->" not in blocks[-1] or "a ciklus maga telepít" not in blocks[-1]:
        problems.append("a kihagyás sora nincs a legutolsó blokkban")
    expect(_rg(ctx, root, "dev-test"), 0, "a deploy kimaradt (dev-test-report.md", problems=problems,
           label="a kapu a kihagyással")
    return done(ctx, problems)


FV_DESC = ("# Sikertelen validálás {n:02d} — cycle-01-x\n\n**Státusz:** {status}\n**Ellenőrzés:** a dev-teszt\n"
           "**Javasolt fázis:** {phase}\n**Kiváltó ok:** `ellenőrzött` — {cause}\n\n## Mi bukott\n\nx\n")
FV_TEMPLATE_PHASE = "nincs — környezeti hiba vagy a drift-korlát, ember dönt"


def _fv_write(root, n, phase, status="Nyitott", cause="a Keycloak nem érhető el"):
    d = root / DTR_DIR
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"failed-validation-{n:02d}.md"
    path.write_text(FV_DESC.format(n=n, status=status, phase=phase, cause=cause), encoding="utf-8")
    return path


def _fv_env_open(ctx):
    """`failed-validation.py env-open`: a legmagasabb sorszámú, nyitott, környezeti hibát mondó leírás
    → `exit 0` az útvonallal és a `Kiváltó ok` sorával (magyarul és angolul is); kódhibás, lezárt,
    hiányzó, `nincs — drift-korlát`, a sablon ki nem töltött értéke, és a környezeti után egy újabb
    kódhibás leírás → `exit 1`."""
    problems = []
    cases = (
        ("környezeti", [("nincs — környezeti hiba", "Nyitott")], 0),
        ("angol", [("none — environment error", "Nyitott")], 0),
        ("kódhiba", [("`06`", "Nyitott")], 1),
        ("lezárt", [("nincs — környezeti hiba", "Lezárva")], 1),
        ("nincs leírás", [], 1),
        ("drift-korlát", [("nincs — drift-korlát", "Nyitott")], 1),
        ("a sablon értéke", [(FV_TEMPLATE_PHASE, "Nyitott")], 1),
        ("környezeti, utána kódhiba", [("nincs — környezeti hiba", "Nyitott"), ("`06`", "Nyitott")], 1),
    )
    for label, descs, code in cases:
        if (ctx.workdir / "proj").exists():
            shutil.rmtree(ctx.workdir / "proj")
        root = project(ctx, conventions(), vcs=False, cycle="cycle-01-x")
        (root / DTR_DIR).mkdir(parents=True, exist_ok=True)
        for i, (phase, status) in enumerate(descs, 1):
            _fv_write(root, i, phase, status)
        r = script(ctx, "failed-validation.py", "env-open", "specs/cycle-01-x", "--folder", "dev-test", cwd=root)
        needles = ("failed-validation-01.md", "Kiváltó ok:", "a Keycloak nem érhető el") if code == 0 else ("NINCS:",)
        expect(r, code, *needles, problems=problems, label=label)
    return done(ctx, problems)


def _fv_close_user_skip(ctx):
    """`failed-validation.py close --user-skip`: a lezáró sor a kihagyást és az okot mondja; az
    újrafuttatás a lezárt leírást kihagyja (`exit 0`, a fájl változatlan); üres ok `exit 2`."""
    problems = []
    root = project(ctx, conventions(), vcs=False, cycle="cycle-01-x")
    path = _fv_write(root, 1, "nincs — környezeti hiba")
    close = lambda reason: script(ctx, "failed-validation.py", "close", "specs/cycle-01-x", "--folder", "dev-test",  # noqa: E731
                                  "--timestamp", "2026-10-21 10:00", "--user-skip", reason, cwd=root)
    expect(close(""), 2, problems=problems, label="üres ok")
    expect(close("a Keycloak nem javítható időben"), 0, problems=problems, label="a kihagyás")
    text = path.read_text(encoding="utf-8")
    want = "**Lezárta:** a dev-teszt a Felhasználó döntésére kimaradt — a Keycloak nem javítható időben — 2026-10-21 10:00"
    if "**Státusz:** Lezárva" not in text or want not in text:
        problems.append("a lezáró sor nem a kihagyást és az okot mondja")
    expect(close("a Keycloak nem javítható időben"), 0, problems=problems, label="újrafuttatás")
    if path.read_text(encoding="utf-8") != text:
        problems.append("az újrafuttatás a lezárt leírást megváltoztatta")
    return done(ctx, problems)


def _pcl_stop_kinds(ctx):
    """`phase-close.py --phase 09 --result stop`: a parancs a hibaleírás `Javasolt fázis` mezőjéből, a
    közös `doc_parsers.fv_phase_kind` sorrendjével — `06` → `/as-implement`, `08` → `/as-doc-sync`,
    `drift-NN` és a drift-korlát → nincs parancs, környezeti hiba → a ciklusvég újra; a sablon ki nem
    töltött („környezeti hiba vagy a drift-korlát”) értéke nem környezeti."""
    problems = []
    root = project(ctx, conventions(), vcs=False, cycle="cycle-01-x")
    want = (("`06`", "/as-implement input:", None), ("`08`", "/as-doc-sync input:", None),
            ("`drift-02`", "Nincs folytató parancs", "/as-merge-deploy-test"),
            ("nincs — drift-korlát", None, "/as-merge-deploy-test"),
            ("nincs — környezeti hiba", "/as-merge-deploy-test", None),
            (FV_TEMPLATE_PHASE, None, "/as-merge-deploy-test"))
    for i, (phase, has, lacks) in enumerate(want, 1):
        path = _fv_write(root, i, phase)
        r = script(ctx, "phase-close.py", "--phase", "09", "--result", "stop", "--cycle", "specs/cycle-01-x",
                   "--failure-description", path.relative_to(root).as_posix(), cwd=root)
        out = (r.stdout or "") + (r.stderr or "")
        if r.returncode != 0 or (has and has not in out) or (lacks and lacks in out):
            problems.append(f"{phase}: rc={r.returncode}, várt: {has or '—'}, tiltott: {lacks or '—'} — {out[-300:]}")
    return done(ctx, problems)


def _dtr_user_skip(ctx):
    """`run-tests.py --dev-test-attempt … --user-skip "<ok>"`: a feltétel (nyitott, környezeti
    hibaleírás) nélkül és üres okkal `exit 2`, a riport nem változik; a feltétel mellett új blokk a
    kihagyás sorával és a `<!-- user-skip -->` jelölővel, a fejléc `kihagyva — <ok>`, a
    `DEPLOY_LAST_SUCCESS` nem íródik; a riport-kapu a jelölős blokknál a dev-teszt artefaktumait nem
    kéri (az okot kiírja), a hibaleírás nélkül bukik; jelölő nélküli legutolsó blokknál a mai útja."""
    problems = []
    root = _dtr_project(ctx)
    skip = lambda reason: script(ctx, "run-tests.py", "--conventions", "conventions.md", "--dev-test-attempt",  # noqa: E731
                                 DTR_DIR, "--user-skip", reason, cwd=root)
    gate = lambda: script(ctx, "report-gate-check.py", "conventions.md", "specs/cycle-01-x",  # noqa: E731
                          "--report-subdir", "test-report/dev-test", cwd=root)
    expect(skip("a Keycloak nem javítható időben"), 2, "env-open", problems=problems, label="hibaleírás nélkül")
    _fv_write(root, 1, "`06`")
    expect(skip("a Keycloak nem javítható időben"), 2, problems=problems, label="kódhiba mellett")
    if (root / DTR_DIR / "dev-test-report.md").exists():
        problems.append("a feltétel nélküli --user-skip riportot írt")
    _fv_write(root, 2, "nincs — környezeti hiba")
    expect(skip("  "), 2, problems=problems, label="üres ok")
    no_gate = gate()
    expect(skip("a Keycloak nem javítható időben"), 0, "Kísérlet 1", problems=problems, label="a kihagyás")
    text = _dtr_text(root)
    block = _dtr_blocks(text)[-1] if _dtr_blocks(text) else ""
    for needle in ("<!-- user-skip -->", "[`failed-validation-02.md`](failed-validation-02.md)",
                   "Kihagyás oka: a Keycloak nem javítható időben", "Kiváltó ok:"):
        if needle not in block:
            problems.append(f"a kihagyás blokkjából hiányzik: {needle!r}")
    if "**Eredmény:** `kihagyva — a Keycloak nem javítható időben`" not in text:
        problems.append("a fejléc nem `kihagyva — <ok>`")
    if (root / ".alespec-env" / "deploy.env").exists():
        problems.append("a --user-skip a DEPLOY_LAST_SUCCESS-t írta")
    expect(gate(), 0, "a Felhasználó döntésére kimaradt", "a Keycloak nem javítható időben", problems=problems,
           label="a kapu a kihagyással")
    (root / DTR_DIR / "failed-validation-02.md").unlink()
    expect(gate(), 1, "hibaleírás", problems=problems, label="a kapu a hibaleírás nélkül")
    _dtr_attempt(ctx, root)
    r = gate()
    if "Felhasználó döntésére" in (r.stdout or "") or r.returncode != no_gate.returncode:
        problems.append("jelölő nélküli legutolsó blokk: a kapu nem a mai útján ment")
    return done(ctx, problems)


RG_ISSUE_TABLE = ("| Teszt-kategória | Eszköz | Riport-generáló parancs | Artefaktum | Fázis |\n|---|---|---|---|---|\n"
                  "| Unit | Gradle (JUnit 5) | `./gradlew test` | `build/reports/tests/test/` | validate |\n"
                  "| E2E | pytest | `pytest e2e --html=e2e-report.html` | `e2e-report.html` | dev-test |\n\n")


def _rg_header(ctx):
    """A kézzel bővített, öt oszlopos tábla (`… | Artefaktum | Fázis`) nem csendes félreolvasás:
    `exit 2` a talált és a várt fejléccel, a `frissítés` paranccsal — a `4`-es jelölő mellett is."""
    root = _rg_project(ctx, table=RG_ISSUE_TABLE)
    _rg_round(root, "dev-test", {"rest-e2e-remote": "PASS"}, {"e2e-report.html": "<html>e</html>"})
    r = _rg(ctx, root, "dev-test")
    problems = []
    expect(r, 2, "Eszköz | Riport-generáló parancs | Artefaktum | Fázis", "Futtatási kategóriák",
           "/as-project-setup frissítés", problems=problems, label="a projekt Fázis oszlopos táblája")
    r = _rg(ctx, _rg_project(ctx, table=RG_OLD_TABLE, marker=3), "dev-test")
    expect(r, 2, "régi alakú", "/as-project-setup frissítés", problems=problems, label="a négyoszlopos tábla szövege")
    if "nem a várt alakú" in (r.stdout + r.stderr):
        problems.append("a négyoszlopos tábla a fejléc-hibát kapta, nem a régi tábla szövegét")
    return done(ctx, problems)


def _rg_pipes(ctx):
    """A cellahatár: az escape nélküli `||` (`… || cp -r …`) `exit 2` a sorral; a `\\|`-es cella egy
    cella, és átmegy."""
    bad = RG_TABLE.replace("| `coverage html` |", "| `coverage html || cp -r htmlcov coverage` |")
    root = _rg_project(ctx, table=bad)
    _rg_round(root, "dev-test", {"rest-e2e-remote": "PASS", "unit": "NOT_RUN"}, {"e2e-report.html": "<html>e</html>"})
    r = _rg(ctx, root, "dev-test")
    problems = []
    expect(r, 2, "coverage html || cp -r htmlcov coverage", "\\|", problems=problems, label="escape nélküli ||")
    shutil.rmtree(root)
    ok = RG_TABLE.replace("| `coverage html` |", "| `coverage html \\|\\| cp -r htmlcov coverage` |")
    root = _rg_project(ctx, table=ok)
    _rg_round(root, "dev-test", {"rest-e2e-remote": "PASS", "unit": "NOT_RUN"}, {"e2e-report.html": "<html>e</html>"})
    expect(_rg(ctx, root, "dev-test"), 0, "e2e-report.html", problems=problems, label="escape-elt \\|\\|")
    return done(ctx, problems)


def _wts_alespec_docs(ctx):
    """A `worktree-setup.py` a gitignore-olt `.alespec-docs/`-ot (a telepítés termékét) átmásolja a
    linked worktree-be — az `/as-help` onnan olvas."""
    files = {".gitignore": ".alespec-docs/*\n", ".alespec-docs/README.md": "# docs\n",
             ".alespec-docs/full-flow.md": "# folyamat\n"}
    root = project(ctx, conventions(), files=files)
    wt = ctx.workdir / "wt"
    git(root, "worktree", "add", "-q", "-b", "feature/cycle-02-y", str(wt))
    problems = []
    if (wt / ".alespec-docs").exists():
        problems.append("a gitignore-olt .alespec-docs/ már a git-től ott van — a próba nem mér")
    r = script(ctx, "worktree-setup.py", str(wt), cwd=root)
    expect(r, 0, problems=problems, label="worktree-setup")
    for rel in (".alespec-docs/README.md", ".alespec-docs/full-flow.md"):
        if not (wt / rel).is_file():
            problems.append(f"hiányzik a worktree-ből: {rel}")
    if git(wt, "status", "--porcelain").stdout.strip():
        problems.append(f"a worktree munkafája nem tiszta: {git(wt, 'status', '--porcelain').stdout.strip()[:200]}")
    return done(ctx, problems)


def _pl_project_owned(ctx):
    """A `.alespec-plugins/` a projekt kódja (a példányok: `<NN>-<név>/config.json`): a
    `review-diff.py` a ciklus diffjébe veszi (a `.alespec-env/` kimarad), a validálás javító
    körének változtatása benne a `write-scope-check.py`-ban sértés (`VALIDATE_DENY`)."""
    problems = []
    cfg = ".alespec-plugins/01-lint/config.json"
    files = {cfg: '{"plugin": "command", "enabled": true}\n', ".alespec-env/x.env": "X=1\n"}
    root = project(ctx, conventions(), files=files, branch="feature/cycle-01-x", cycle="cycle-01-x")
    for rel, text in {cfg: '{"plugin": "command", "enabled": false}\n', ".alespec-env/x.env": "X=2\n"}.items():
        (root / rel).write_text(text, encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 06-implement")
    r = script(ctx, "review-diff.py", "--target", "main", "--out", RDF_OUT, cwd=root)
    expect(r, 0, problems=problems, label="review-diff")
    heads = _rdf_heads((root / RDF_OUT).read_text(encoding="utf-8")) if (root / RDF_OUT).is_file() else []
    if heads != [cfg]:
        problems.append(f"review-diff: a diff fájljai {heads}")
    snap = "specs/cycle-01-x/test-report/validate/round-01/scope-before.json"
    r = script(ctx, "write-scope-check.py", "specs/cycle-01-x", "--snapshot", snap, cwd=root)
    expect(r, 0, problems=problems, label="--snapshot")
    (root / cfg).write_text('{"plugin": "command", "enabled": true, "run": []}\n', encoding="utf-8")
    r = script(ctx, "write-scope-check.py", "specs/cycle-01-x", "--compare", snap, cwd=root)
    expect(r, 1, "VERDICT: OUTSIDE", cfg, problems=problems, label="--compare (VALIDATE_DENY)")
    return done(ctx, problems)


def _install_plugin_marked_forms(ctx):
    """improve-list36 — Windows PowerShell 5.1 a natív programnak az üres argumentumot eldobja: a
    `--marked ""` ott `--marked` lett, és a nyilas választó a pluginlista helyett a használati hibát
    mutatta. A segéd a `--marked=a,b` és az érték nélküli `--marked` alakot is elfogadja; az
    `install-plugin.ps1` az egybeírt alakot adja, és a futás idejére UTF-8-ra állítja a konzol kimenetét."""
    from . import layout
    from .matrix import Combo
    problems = []
    root = ctx.workdir / "proj"
    root.mkdir(parents=True, exist_ok=True)
    res = layout.install(Combo("claude", "en", "en"), root)
    if res.returncode != 0:
        return done(ctx, [f"a telepítés bukott: {res.stderr[-300:]}"])
    helper = [sys.executable, str(SCRIPTS / "install-helper.py"), "--plugin", "list", str(ROOT), str(root)]
    for extra in (["--marked=", "--cursor", "2"], ["--marked", "--cursor", "2"], ["--marked"],
                  ["--marked=semgrep,zap"], ["--marked", "semgrep", "--cursor", "1"]):
        r = ctx.run(helper + extra, stdin_devnull=True, timeout=120)
        if r.returncode != 0 or "Usage" in r.stdout + r.stderr or "semgrep" not in r.stdout:
            problems.append(f"list {' '.join(extra)}: rc={r.returncode} {(r.stdout + r.stderr)[-200:]}")
    ps1 = (ROOT / "install-plugin.ps1").read_text(encoding="utf-8-sig")
    if '"--marked", (' in ps1 or '"--marked=$(' not in ps1:
        problems.append("az install-plugin.ps1 a --marked értékét külön argumentumként adja (PS 5.1 eldobja az üreset)")
    if "OutputEncoding" not in ps1:
        problems.append("az install-plugin.ps1 nem állítja UTF-8-ra a konzol kimenetét")
    return done(ctx, problems)


# ── install-helper --history — a gépen lévő telepítések listája ─────────────────────────────

def _hist(ctx, hist, *args, env=None):
    """`install-helper.py --history <args>` a megadott lista-fájllal (a lista bekapcsolva)."""
    full_env = dict(os.environ, ALESPEC_NO_HISTORY="", NO_COLOR="1")
    full_env.update(env or {})
    cmd, rest = args[0], args[1:]
    return ctx.run([sys.executable, str(SCRIPTS / "install-helper.py"), "--history", cmd, str(hist), *rest],
                   env=full_env, stdin_devnull=True, timeout=600)


def _hist_projects(ctx):
    """Két telepített projekt és egy régi (fájllista nélküli) napló a munkamappában: `p1` claude
    (gyakorló) + codex, `p2` cursor centralizált, szabály alapú zárással (`none`), `p3` régi."""
    from . import layout
    from .matrix import Combo
    p1, p2, p3 = (ctx.workdir / n for n in ("p1", "p2", "p3"))
    for p in (p1, p2, p3):
        p.mkdir(parents=True, exist_ok=True)
    for combo, dest, extra in ((Combo("claude", "hu", "hu"), p1, ("--training-mode",)),
                               (Combo("codex", "en", "en"), p1, ()),
                               (Combo("cursor", "en", "en"), p2,
                                ("--sdd-mode", "centralized", "--ci-agent", "none", "--git-provider", "github"))):
        res = layout.install(combo, dest, extra_args=extra)
        if res.returncode != 0:
            raise RuntimeError(f"a telepítés bukott ({combo.key}): {(res.stdout + res.stderr)[-300:]}")
    (p3 / ".claude").mkdir()
    (p3 / ".claude/alespec-install.json").write_text("{}", encoding="utf-8")
    return p1, p2, p3


def _history_forms(ctx):
    """A lista: a régi `LAST_PROJECT_PATH=` alak az első íráskor új formába (`PROJECT=` sorok,
    `LAST=`), ismétlés nélkül; `ALESPEC_NO_HISTORY=1` mellett se nem olvas, se nem ír; a `forget`
    csak az ágens nélküli projektet veszi le."""
    problems = []
    hist = ctx.workdir / "history"
    a, b = ctx.workdir / "a", ctx.workdir / "b"
    a.mkdir(); b.mkdir()
    hist.write_text(f"# régi\nLAST_PROJECT_PATH={a}\nLAST_PLATFORM=claude\n", encoding="utf-8")
    r = _hist(ctx, hist, "last")
    if r.stdout.strip() != str(a):
        problems.append(f"last a régi alakból: {r.stdout!r}")
    _hist(ctx, hist, "add", str(b))
    _hist(ctx, hist, "add", str(a))
    lines = hist.read_text(encoding="utf-8").splitlines()
    if [l for l in lines if l.startswith("PROJECT=")] != [f"PROJECT={a}", f"PROJECT={b}"] \
            or f"LAST={a}" not in lines or any(l.startswith("LAST_PROJECT_PATH=") for l in lines):
        problems.append(f"az új forma: {lines}")
    before = hist.read_bytes()
    r = _hist(ctx, hist, "add", str(ctx.workdir / "c"), env={"ALESPEC_NO_HISTORY": "1"})
    r2 = _hist(ctx, hist, "last", env={"ALESPEC_NO_HISTORY": "1"})
    if hist.read_bytes() != before or r2.stdout.strip():
        problems.append("ALESPEC_NO_HISTORY=1: írt vagy olvasott")
    (b / ".claude").mkdir()
    (b / ".claude/alespec-install.json").write_text("{}", encoding="utf-8")
    _hist(ctx, hist, "forget", str(b))
    if f"PROJECT={b}" not in hist.read_text(encoding="utf-8"):
        problems.append("forget: levette az ágenssel bíró projektet")
    _hist(ctx, hist, "forget", str(a))
    text = hist.read_text(encoding="utf-8")
    if f"PROJECT={a}" in text or f"LAST={b}" not in text:
        problems.append(f"forget: az ágens nélküli projekt maradt, vagy a legutóbbi nem lépett: {text}")
    return done(ctx, problems)


def _history_discover(ctx):
    """A felderítés: a sorokban a platform, a verzió és a beállítások (gyakorló mód, local CI / remote
    CI with no alespec, a nyelvek); a régi napló pipálhatatlan, a szövegével; a törölt útvonal egyszer
    `-> deleted`, utána lekerül; a forrásnál újabb verzió jelölve, alapból nincs kipipálva; a pipa
    projektre, `all`-ra, ágensre; a 3-as pont választása és az ágens beállításai."""
    import json
    problems = []
    try:
        p1, p2, p3 = _hist_projects(ctx)
    except RuntimeError as exc:
        return done(ctx, [str(exc)])
    gone = ctx.workdir / "gone"
    hist = ctx.workdir / "history"
    hist.write_text("".join(f"PROJECT={p}\n" for p in (p1, p2, p3, gone)) + f"LAST={gone}\n", encoding="utf-8")
    reg = p2 / ".cursor/alespec-install.json"
    d = json.loads(reg.read_text(encoding="utf-8"))
    d.update(version="v99.0.0", base_version="v99.0.0", commits_since=0)
    reg.write_text(json.dumps(d), encoding="utf-8")
    r = _hist(ctx, hist, "scan", str(ROOT))
    expect(r, 0, f"{gone}: -> deleted", "HISTORY live=3", problems=problems, label="scan")
    r = _hist(ctx, hist, "scan", str(ROOT))
    if "deleted" in r.stdout or str(gone) in hist.read_text(encoding="utf-8"):
        problems.append("a törölt útvonal másodszor is megjelent, vagy a listán maradt")
    r = _hist(ctx, hist, "rows", str(ROOT), "--mode", "update")
    expect(r, 0, "ROWS n=8 marked=1.1,1.2", problems=problems, label="rows (az újabb nincs kipipálva)")
    r = _hist(ctx, hist, "draw", str(ROOT), "--mode", "update", "--cursor", "1")
    expect(r, 0, "Every agent in every folder keeps its ale-spec installation settings.",
           "[ ] all", "[x] /", "training mode · local CI · project: hu · prompts: hu",
           "remote CI with no alespec", "newer than the source: v99.0.0 >",
           "old installation, its settings are unknown — reinstall it once with option 3",
           problems=problems, label="draw")
    for row, marked, want in ((2, "1.1,1.2", "MARKED \n"), (1, "1.1", "MARKED 1.1,1.2,2.1\n"),
                              (3, "", "MARKED 1.1\n")):
        r = _hist(ctx, hist, "toggle", str(ROOT), "--mode", "update", f"--marked={marked}", "--row", str(row))
        if not r.stdout.startswith(want):
            problems.append(f"toggle sor {row} ({marked}): {r.stdout!r}")
    r = _hist(ctx, hist, "toggle", str(ROOT), "--mode", "update", "--marked=", "--row", "8")
    expect(r, 0, "MSG", "old installation", problems=problems, label="toggle régi")
    r = _hist(ctx, hist, "pick", str(ROOT), "--row", "5")
    expect(r, 0, f"PICK path={p2}\tplatform=cursor", problems=problems, label="pick ágens")
    r = _hist(ctx, hist, "pick", str(ROOT), "--row", "8")
    expect(r, 0, "PICK path=\n", problems=problems, label="pick útvonal-sor")
    r = _hist(ctx, hist, "draw", str(ROOT), "--mode", "select", "--cursor", "8")
    expect(r, 0, "not on the list — I'll enter the project path", problems=problems, label="draw select")
    r = _hist(ctx, hist, "settings", str(ROOT), str(p2), "cursor")
    expect(r, 0, "SDD_MODE=centralized", "CI_AGENT=none", "GIT_PROVIDER=github", problems=problems,
           label="settings centralizált")
    r = _hist(ctx, hist, "settings", str(ROOT), str(p1), "claude")
    expect(r, 0, "PROMPT_LANG=hu", "TRAINING=1", "SDD_MODE=isolated", problems=problems, label="settings gyakorló")
    return done(ctx, problems)


def _history_update(ctx):
    """A tömeges frissítés: minden frissíthető ágens a saját beállításaival (a napló beállítás-mezői
    változatlanok, a gyakorló mód marad); a helyben módosított keretfájlú ágens kimarad
    (`conflict — run option 3`), a régi napló és a forrásnál újabb verzió is, összesítéssel, `exit 1`;
    `--path` csak azt a projektet; jelöléssel csak a kipipáltat."""
    import json
    problems = []
    try:
        p1, p2, p3 = _hist_projects(ctx)
    except RuntimeError as exc:
        return done(ctx, [str(exc)])
    hist = ctx.workdir / "history"
    hist.write_text("".join(f"PROJECT={p}\n" for p in (p1, p2, p3)) + f"LAST={p3}\n", encoding="utf-8")
    keys = ("platform", "prompt_lang", "project_lang", "git_provider", "docs_base_url", "training_mode")

    def snap(path):
        d = json.loads(path.read_text(encoding="utf-8"))
        return {k: d.get(k) for k in keys}, d.get("installed_at")

    before = {rel: snap(p1 / rel) for rel in (".claude/alespec-install.json", ".codex/alespec-install.json")}
    before_p2 = snap(p2 / ".cursor/alespec-install.json")
    agent = sorted((p1 / ".codex/agents").iterdir())[0]
    agent.write_text(agent.read_text(encoding="utf-8") + "\n# helyben\n", encoding="utf-8")
    import time
    time.sleep(1.1)
    r = _hist(ctx, hist, "update", str(ROOT))
    expect(r, 1, "2 updated, 2 skipped", f"{p1} · codex: conflict — run option 3",
           f"{p3} · claude: old installation", problems=problems, label="update minden")
    now = snap(p1 / ".claude/alespec-install.json")
    if now[0] != before[".claude/alespec-install.json"][0] or now[1] == before[".claude/alespec-install.json"][1]:
        problems.append(f"claude: a beállítás változott vagy nem frissült: {now} / {before['.claude/alespec-install.json']}")
    if now[0].get("training_mode") is not True:
        problems.append("a gyakorló mód elveszett")
    if snap(p1 / ".codex/alespec-install.json")[1] != before[".codex/alespec-install.json"][1]:
        problems.append("az ütköző codex mégis frissült")
    if snap(p2 / ".cursor/alespec-install.json")[0] != before_p2[0] or not (p2 / ".ci/README.md").is_file():
        problems.append("a centralizált cursor beállítása vagy a .ci/ README-je változott")
    r = _hist(ctx, hist, "update", str(ROOT), "--path", str(p2))
    expect(r, 0, "1 updated, 0 skipped", problems=problems, label="update --path")
    if str(p1) in r.stdout:
        problems.append("--path mellett más projektet is érintett")
    r = _hist(ctx, hist, "update", str(ROOT), "--marked=2.1")
    expect(r, 0, "1 updated, 0 skipped", problems=problems, label="update jelöléssel")
    return done(ctx, problems)


def _history_real_file(ctx):
    """A tesztek nem írják a valódi repó `history`-ját: a futtató `ALESPEC_NO_HISTORY=1`-et állít, és
    egy `--path`-os telepítés a valódi forrásból a fájlt nem hozza létre és nem változtatja."""
    from . import layout
    from .matrix import Combo
    problems = []
    if os.environ.get("ALESPEC_NO_HISTORY") != "1":
        problems.append("a futtató nem állítja az ALESPEC_NO_HISTORY=1-et")
    real = ROOT / "history"
    before = real.read_bytes() if real.is_file() else None
    dest = ctx.workdir / "proj"
    dest.mkdir()
    res = layout.install(Combo("claude", "en", "en"), dest)
    if res.returncode != 0:
        problems.append(f"a telepítés bukott: {res.stderr[-300:]}")
    after = real.read_bytes() if real.is_file() else None
    if after != before:
        problems.append("a valódi history megváltozott")
    return done(ctx, problems)


def _install_plugins_upgrade(ctx):
    """A keret telepítője a plugin-kódból csak az alap hármast hozza (`agent`, `mcp`,
    `sonar-local`, példány nélkül), a nyilvántartás `plugins` mezőjébe
    írva; az `install-plugin` magja (`install-helper.py --plugin`) egy továbbit telepít és egyet
    eltávolít; az újratelepítés a nyilvántartás pluginjait megtartja (az eltávolított nem jön
    vissza), és a régi telepítés `sonar_common.py` / `sonar-gate.py` scriptjét — a
    nyilvántartásban állt, a keret már nem szállítja — eltávolítja; a `.alespec-plugins/`
    mappát a README-vel már az első telepítés létrehozza (példány nélkül), az új (példány-)
    modell szövegével; a példánnyal bíró kódra az újratelepítés és az `install-plugin` frissítése sem ír
    önteszt-figyelmeztetést."""
    import hashlib
    from . import layout
    from .matrix import Combo
    problems = []
    root = ctx.workdir / "proj"
    root.mkdir(parents=True, exist_ok=True)
    combo = Combo("claude", "hu", "hu")
    res = layout.install(combo, root)
    if res.returncode != 0:
        return done(ctx, [f"az első telepítés bukott: {res.stderr[-300:]}"])
    sdir = root / ".claude" / "scripts"
    reg_path = root / ".claude" / "alespec-install.json"

    def installed():
        return sorted(d.name for d in (sdir / "plugins").iterdir() if d.is_dir())

    def registered():
        return sorted(json.loads(reg_path.read_text(encoding="utf-8")).get("plugins") or {})

    if installed() != ["agent", "mcp", "sonar-local"] or registered() != installed():
        problems.append(f"az első telepítés pluginjai: {installed()}, nyilvántartva: {registered()}")
    if sorted(x.name for x in (root / ".alespec-plugins").iterdir()) != ["README.md"]:
        problems.append("a telepítő a .alespec-plugins/ mappába a README-n kívül mást is írt (vagy a README hiányzik)")
    helper = [sys.executable, str(SCRIPTS / "install-helper.py"), "--plugin"]
    for args in (["install", str(ROOT), str(root), "semgrep"],
                 ["uninstall", str(ROOT), str(root), "sonar-local"]):
        r = ctx.run(helper + args, stdin_devnull=True, timeout=120)
        if r.returncode != 0:
            problems.append(f"--plugin {args[0]}: rc={r.returncode} — {(r.stdout + r.stderr)[-240:]}")
    reg = json.loads(reg_path.read_text(encoding="utf-8"))
    if not any(rel.startswith(".claude/scripts/plugins/semgrep/") for rel in reg["files"]):
        problems.append("a semgrep fájljai nincsenek a nyilvántartás `files` listájában")
    for name in ("sonar_common.py", "sonar-gate.py"):
        data = f"# a régi telepítés {name}\n".encode()
        (sdir / name).write_bytes(data)
        reg["files"][f".claude/scripts/{name}"] = hashlib.sha256(data).hexdigest()
    reg_path.write_text(json.dumps(reg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (root / ".alespec-plugins" / "01-lint").mkdir(parents=True)
    (root / ".alespec-plugins" / "01-lint" / "config.json").write_text(
        '{"plugin": "semgrep", "enabled": true, "run": []}\n', encoding="utf-8")
    res = layout.install(combo, root, extra_args=["--force"])
    if res.returncode != 0:
        return done(ctx, [f"az újratelepítés bukott: {res.stderr[-300:]}"])
    # a példánnyal bíró kód: se önteszt-figyelmeztetés, se „példány nélkül” felsorolás
    out = (res.stdout or "") + (res.stderr or "")
    bare = [ln for ln in out.splitlines() if "no instance" in ln or "példány nélkül" in ln]
    if any("Plugin semgrep: ⚠" in ln for ln in out.splitlines()) or any("semgrep" in ln for ln in bare):
        problems.append("újratelepítéskor a példánnyal bíró semgrep-kódra is figyelmeztet / példány nélkülinek mondja")
    if installed() != ["agent", "mcp", "semgrep"] or registered() != installed():
        problems.append(f"újratelepítés után a pluginok: {installed()}, nyilvántartva: {registered()}")
    for name in ("sonar_common.py", "sonar-gate.py"):
        if (sdir / name).exists():
            problems.append(f"frissítés után megmaradt: .claude/scripts/{name}")
    readme = root / ".alespec-plugins" / "README.md"
    if not readme.is_file() or "config.json" not in readme.read_text(encoding="utf-8"):
        problems.append("a meglévő .alespec-plugins/ mappába nem került (az új) README")
    reg = json.loads(reg_path.read_text(encoding="utf-8"))
    if ".alespec-plugins/README.md" not in reg.get("files", {}):
        problems.append("a .alespec-plugins/README.md nincs a nyilvántartásban")
    # az `install-plugin` útja: a gyári alapértékkel csak a beállítást hiányoló kód (`testmo`, üres `mode`)
    # példány nélkül nem ijeszt önteszt-figyelmeztetéssel (improve-list36: `pl_selftest_config`), csak a
    # `plugin setup` teendőjét írja; egy beállított példány mellett a frissítése sem figyelmeztet
    r = ctx.run(helper + ["install", str(ROOT), str(root), "testmo"], stdin_devnull=True, timeout=120)
    if "self-test" in r.stdout + r.stderr or "plugin setup" not in r.stdout + r.stderr:
        problems.append(f"az install-plugin a példány nélküli testmo-ra: {(r.stdout + r.stderr)[-240:]}")
    (root / ".alespec-plugins" / "02-testmo").mkdir(parents=True)
    (root / ".alespec-plugins" / "02-testmo" / "config.json").write_text(
        '{"plugin": "testmo", "enabled": true, "run": []}\n', encoding="utf-8")
    r = ctx.run(helper + ["install", str(ROOT), str(root), "testmo"], stdin_devnull=True, timeout=120)
    if r.returncode != 0 or "self-test" in r.stdout + r.stderr:
        problems.append(f"az install-plugin a példánnyal bíró testmo-ra is figyelmeztet: {(r.stdout + r.stderr)[-240:]}")
    return done(ctx, problems)


# ── a `6`-os formátum ─────────────────────────────────────────────────────────

STATIC_TABLE = ("\n## Statikus és biztonsági ellenőrzések\n\n| Ellenőrzés | Parancs | Bukás | Fázis |\n"
                "|---|---|---|---|\n")


def _cc_upgrade(ctx):
    """E5 — a `6` → `8` átvezetés (`conventions-check.py upgrade --apply`): a statikus tábla két
    sorából két `command` példány az `implement_check` ponton (a sor neve, a parancs szó szerint, a
    `{round}` `{out_dir}`-re írva, a `priority` a sorrendben), a `plugin:` sor kimarad
    (figyelmeztetés), a szakasz törölve, a jelölő `7`; a `command` plugin a `{out_dir}`-t
    behelyettesíti; a második futás tétel nélküli; üres táblánál csak a szakasz törlődik; a régi
    (`6`-os) jelölőn a fázis belépője megáll (`frissítés`), a mai `8`-ason nem."""
    problems = []
    root = ctx.workdir / "up"
    root.mkdir(parents=True, exist_ok=True)
    (root / ".alespec-plugins" / "01-sonar-local").mkdir(parents=True)
    old = (STATIC_TABLE + "| lint | `echo lint > {round}/lint.txt` | kilépő kód ≠ 0 | implement |\n"
           "| Type Check | `true` | kilépő kód ≠ 0 | implement |\n"
           "| sonar | `x` | `plugin: sonar` | validate |\n\n## Kockázatok\n\nnincs\n")
    conv = set_marker(conventions(), 7) + old
    (root / "conventions.md").write_text(conv, encoding="utf-8")
    r = script(ctx, "conventions-check.py", "upgrade", "--conventions", "conventions.md", cwd=root)
    expect(r, 1, "7 → 10", "02-lint", "03-type-check", "`plugin:` sor", problems=problems, label="a tételek")
    r = script(ctx, "conventions-check.py", "upgrade", "--apply", "--conventions", "conventions.md", cwd=root)
    expect(r, 0, "plugin-run.py --check 02-lint", problems=problems, label="--apply")
    text = (root / "conventions.md").read_text(encoding="utf-8")
    if "**Konvenciók formátuma:** 10" not in text or "Statikus és biztonsági" in text or "## Kockázatok" not in text:
        problems.append("az átvezetés után: a jelölő nem 10, a szakasz maradt, vagy a következő szakasz sérült")
    for name, cmd, prio in (("02-lint", "echo lint > {out_dir}/lint.txt", 10), ("03-type-check", "true", 20)):
        cfg_path = root / ".alespec-plugins" / name / "config.json"
        cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.is_file() else {}
        if cfg.get("plugin") != "command" or cfg.get("run") != [{"point": "implement_check", "priority": prio}] \
                or (cfg.get("plugin_settings") or {}).get("cmd") != cmd:
            problems.append(f"{name}: a példány configja: {cfg}")
    if any("sonar" in d.name and d.name != "01-sonar-local" for d in (root / ".alespec-plugins").iterdir()):
        problems.append("a `plugin:` sorból is példány lett")
    r = script(ctx, "conventions-check.py", "values", "--conventions", "conventions.md", cwd=root)
    expect(r, 0, problems=problems, label="values az átvezetés után")
    r = script(ctx, "conventions-check.py", "upgrade", "--conventions", "conventions.md", cwd=root)
    expect(r, 0, "már a `10` formátumban", problems=problems, label="második futás")
    git(root, "init", "-q", "-b", "main")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    env = dict(os.environ, AS_PLUGIN_CODE_DIR=str(SCRIPTS.parent / "plugins"))
    rd = "specs/cycle-01-x/test-report/implement"
    r = script(ctx, "plugin-run.py", "--point", "implement_check", "--round-dir", rd, cwd=root, env=env)
    expect(r, 0, "02-lint (command, command): PASS", problems=problems, label="a példány fut")
    out = root / rd / "plugins/implement_check/attempt-01/02-lint/lint.txt"
    if not out.is_file():
        problems.append("a `{out_dir}` helyőrző nincs behelyettesítve (nincs `lint.txt` a példány mappájában)")
    root2 = ctx.workdir / "empty"
    root2.mkdir()
    (root2 / "conventions.md").write_text(set_marker(conventions(), 7) + STATIC_TABLE, encoding="utf-8")
    r = script(ctx, "conventions-check.py", "upgrade", "--apply", "--conventions", "conventions.md", cwd=root2)
    expect(r, 0, problems=problems, label="üres tábla --apply")
    text = (root2 / "conventions.md").read_text(encoding="utf-8")
    if "Statikus és biztonsági" in text or (root2 / ".alespec-plugins").exists() or "formátuma:** 10" not in text:
        problems.append("üres táblánál: nem csak a szakasz törlődött (és a jelölő)")
    root = project(ctx, set_marker(conventions(), 6))
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    expect(r, 1, "/as-project-setup frissítés", problems=problems, label="a 6-os fájl a belépőn")
    (root / "conventions.md").write_text(conventions(), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    if "frissítés" in (r.stdout or "") + (r.stderr or ""):
        problems.append(f"a 7-es fájl a belépőn: {(r.stdout or '')[-200:]}")
    return done(ctx, problems)



def _cc_upgrade_prefix(ctx):
    """E5/b — a `7` → `8` átvezetés: a `Tesztfájl-helyek` tábla `Prefix` oszlopa kategóriánként a javasolt
    prefixszel (`unit` → `U`, `ui` → ütközés miatt `UI`, `e2e-dev` → `E2E-DEV`, a kézi `manual` → `M`, a
    minta nélküli `coverage` → `—`), a régi egyfájlos leltárhoz az átalakítás tétele és a következő parancs;
    az `--apply` után a jelölő `8`, a tábla három oszlopos, a második futás tétel nélküli."""
    problems = []
    root = ctx.workdir / "up8"
    (root / "docs-generated").mkdir(parents=True)
    (root / "docs-generated" / "test-description.md").write_text("# Leltár\n", encoding="utf-8")
    table = ("## Teszt-futtatás\n\n**Teszt-kategóriák:** unit, ui, e2e-dev, manual, coverage\n\n### Tesztfájl-helyek\n\n"
             "| Kategória | Glob |\n|---|---|\n| unit | `test/unit/**` |\n| ui | `test/ui/**` |\n"
             "| e2e-dev | `test/e2e/**` |\n| manual | — |\n| coverage | — |\n\n## Kockázatok\n\nnincs\n")
    (root / "conventions.md").write_text("# Projekt konvenciók\n\n**Konvenciók formátuma:** 7\n\n" + table,
                                         encoding="utf-8")
    r = script(ctx, "conventions-check.py", "upgrade", "--conventions", "conventions.md", cwd=root)
    expect(r, 1, "`unit` → `U`", "`ui` → `UI`", "`e2e-dev` → `E2E-DEV`", "`manual` → `M`", "`coverage` → `—`",
           "test-description.md", "7 → 10", problems=problems, label="a tételek")
    r = script(ctx, "conventions-check.py", "upgrade", "--apply", "--conventions", "conventions.md", cwd=root)
    expect(r, 0, "test-inventory-check.py --migrate", problems=problems, label="--apply")
    text = (root / "conventions.md").read_text(encoding="utf-8")
    for want in ("**Konvenciók formátuma:** 10", "| Kategória | Glob | Prefix |", "|---|---|---|",
                 "| unit | `test/unit/**` | `U` |", "| e2e-dev | `test/e2e/**` | `E2E-DEV` |", "| manual | — | `M` |",
                 "| coverage | — | — |", "## Kockázatok"):
        if want not in text:
            problems.append(f"az átvezetés után hiányzik: {want!r}")
    (root / "docs-generated" / "test-description.md").unlink()
    r = script(ctx, "conventions-check.py", "upgrade", "--conventions", "conventions.md", cwd=root)
    expect(r, 0, "már a `10` formátumban", problems=problems, label="második futás")
    return done(ctx, problems)

def _mac_suspended(vcs):
    def run(ctx):
        cyc = "cycle-03-x"
        root = project(ctx, conventions(vcs=vcs), vcs=vcs, cycle=cyc,
                       files={f"specs/{cyc}/suspended.md": "# felfüggesztve\n"})
        problems = []
        r = script(ctx, "main-ahead-check.py", "--skill", "as-merge-deploy-test", "--cycle",
                   f"specs/{cyc}", cwd=root)
        expect(r, 1, "/as-synchronize input: @specs/cycle-03-x", "Javaslat",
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
    root = project(ctx, conventions(dev="needed", trial="needed"))
    problems = []
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", cwd=root)
    expect(r, 0, "⚠", "Deploy állapota: needed", "Próba-telepítés állapota: needed",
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


COND_FILES_ROW = "| `files` | `deploy/**` | a telepítő készlet |\n"


def _deploy_state_no_files_row(ctx):
    """A feltétel-tábla `files` sora a `ready` dev deploy és a `ready` próba-telepítés mellett
    kötelező (`--deploy-state` `exit 2`, a szakasz nevével); a hiányzó szakasz hiba a pótlás
    parancsával; `files` sorral mindkettő zöld."""
    problems = []
    ready = conventions(dev="ready").replace("**Deploy állapota:** `ready`\n", DT_READY)
    root = project(ctx, ready.replace(COND_FILES_ROW, ""))
    r = script(ctx, "run-tests.py", "--deploy-state", "--conventions", "conventions.md", cwd=root)
    expect(r, 2, "Telepítést érintő változások", "nincs `files` sor", problems=problems, label="ready dev, files nélkül")
    (root / "conventions.md").write_text(ready, encoding="utf-8")
    r = script(ctx, "run-tests.py", "--deploy-state", "--conventions", "conventions.md", cwd=root)
    expect(r, 0, "deploy/**", problems=problems, label="ready dev, files sorral")
    hook = root / ".alespec-hooks" / "sandbox.sh"
    hook.parent.mkdir(parents=True, exist_ok=True)
    hook.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    trial = conventions(trial="ready", mode="`sandbox`")
    (root / "conventions.md").write_text(trial.replace(COND_FILES_ROW, ""), encoding="utf-8")
    r = script(ctx, "run-tests.py", "--deploy-state", "--conventions", "conventions.md", cwd=root)
    expect(r, 2, "Próba-telepítés állapota", "nincs `files` sor", problems=problems, label="ready próba, files nélkül")
    cut = trial.index("## Telepítést érintő változások")
    (root / "conventions.md").write_text(trial[:cut] + trial[trial.index("## HTTPS"):], encoding="utf-8")
    r = script(ctx, "run-tests.py", "--deploy-state", "--conventions", "conventions.md", cwd=root)
    expect(r, 2, "a `## Telepítést érintő változások` szakasz hiányzik", "/as-project-setup deploy",
           problems=problems, label="a szakasz hiányzik")
    return done(ctx, problems)


def _cc_support_code(ctx):
    """A `## Tesztelési segédkód` tábla a `conventions-check.py values`-ban: a jó tábla és a hiányzó szakasz
    tiszta; az üres `Glob` cella, az abszolút út, a `..`-t tartalmazó minta és az ismétlődő sor `exit 1` a sor
    helyével és a `/as-project-setup support-code` paranccsal."""
    problems = []
    good = ("## Tesztelési segédkód\n\n| Glob | Miért |\n|---|---|\n| `mocks/**` | a mockok |\n"
            "| `test-apps/**` | a teszt-appok |\n\n")
    root = project(ctx, bound_conventions() + good)
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 0, "rendben", problems=problems, label="jó tábla")
    (root / "conventions.md").write_text(bound_conventions(), encoding="utf-8")
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 0, "rendben", problems=problems,
           label="hiányzó szakasz")
    bad = [("| — | x |", "üres a `Glob` cella", "üres cella"),
           ("| `/opt/mocks/**` | x |", "abszolút út", "abszolút út"),
           ("| `../shared/**` | x |", "`..`-t tartalmaz", "dotdot"),
           ("| `mocks/**` | újra |", "ismétlődik", "ismétlés")]
    for row, needle, label in bad:
        text = bound_conventions() + good.replace("| `test-apps/**` | a teszt-appok |\n",
                                                  "| `test-apps/**` | a teszt-appok |\n" + row + "\n")
        (root / "conventions.md").write_text(text, encoding="utf-8")
        line = next(i for i, l in enumerate(text.splitlines(), 1) if l == row)
        expect(script(ctx, "conventions-check.py", "values", cwd=root), 1, f"conventions.md:{line}", needle,
               "/as-project-setup support-code", problems=problems, label=label)
    return done(ctx, problems)


def _cc_deploy_conditions(ctx):
    """A feltétel-tábla és a két mező a `conventions-check.py`-ban és a `--deploy-state`-ben: az
    üres minta, az ismeretlen fajta és az ismeretlen `config` érték `values` `exit 1` a sor
    helyével; a `yes` útvonal nélkül és a `no — <indok>` útvonallal `--deploy-state` `exit 2`;
    az indok nélküli `no` hiba; a `get dev-deploy-validate` / `dev-deploy-route` az értéket adja."""
    problems = []
    root = project(ctx, bound_conventions())
    expect(script(ctx, "conventions-check.py", "values", cwd=root), 0, "rendben", problems=problems, label="tiszta")
    bad = [("| `files` | — | x |\n", "üres vagy hiányos", "üres minta"),
           ("| `fájl` | `x/**` | x |\n", "fajtája ismeretlen: `fájl`", "ismeretlen fajta"),
           ("| `config` | `secret` | x |\n", "`config` sorának értéke ismeretlen: `secret`", "ismeretlen config")]
    for row, needle, label in bad:
        text = bound_conventions().replace(COND_FILES_ROW, COND_FILES_ROW + row)
        (root / "conventions.md").write_text(text, encoding="utf-8")
        line = next(i for i, l in enumerate(text.splitlines(), 1) if l == row.rstrip("\n"))
        expect(script(ctx, "conventions-check.py", "values", cwd=root), 1, f"conventions.md:{line}", needle,
               "/as-project-setup deploy", problems=problems, label=label)
    for devval, route, code, needle, label in (
            ("`yes`", "—", 2, "Dev deploy útvonala", "yes útvonal nélkül"),
            ("`no — kézzel teszteljük`", "`all`", 2, "csak `yes` mellett", "no útvonallal"),
            ("`no`", "—", 2, "indok nélkül", "no indok nélkül"),
            ("`yes`", "`no-pr`", 0, "Deploy állapota", "yes no-pr")):
        (root / "conventions.md").write_text(bound_conventions(devval=devval, route=route), encoding="utf-8")
        r = script(ctx, "run-tests.py", "--deploy-state", "--allow-undecided", "--conventions", "conventions.md",
                   cwd=root)
        expect(r, code, needle, problems=problems, label=label)
    r = script(ctx, "conventions-check.py", "get", "dev-deploy-validate", cwd=root)
    expect(r, 0, "yes", problems=problems, label="get dev-deploy-validate")
    r = script(ctx, "conventions-check.py", "get", "dev-deploy-route", cwd=root)
    expect(r, 0, "no-pr", problems=problems, label="get dev-deploy-route")
    return done(ctx, problems)


def _mac_format_4(ctx):
    """A `4`-es formátumú `conventions.md` (a `Telepítési fájlok` mezővel, feltétel-tábla nélkül) a
    fázis belépőjén megáll, a `frissítés` parancsával."""
    problems = []
    text = set_marker(conventions(), 4)
    cut = text.index("## Telepítést érintő változások")
    text = text[:cut] + text[text.index("## HTTPS"):]
    text = text.replace("**Próba-telepítés állapota:**", "**Telepítési fájlok:** `deploy/**`\n**Próba-telepítés állapota:**")
    root = project(ctx, text)
    r = script(ctx, "main-ahead-check.py", "--skill", "write-spec", cwd=root)
    expect(r, 1, "régi formátumú", "`4`", "/as-project-setup frissítés", problems=problems, label="jelölő 4")
    return done(ctx, problems)


def _sandbox_open(state):
    def run(ctx):
        cyc = "cycle-01-x"
        plan = ("# Terv\n\n**Telepítést érint:** igen — új konfigurációs kulcs\n"
                "**Telepítés kipróbálása a validálásban:** igen — kipróbáljuk\n")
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


def _install_ci_agent_none(ctx):
    """A szabály alapú központosított zárás (L35-D14, `--ci-agent none`): a `.ci/`-ben csak a
    `README.md` áll a `CI_AGENT="none"` és a `CI_PROVIDER` sorral, belépő nélkül; az ágens-fájlok a
    `.gitignore`-ban (mint izolált úton); a `--print-git-provider` a README-ből örököl; az ágenses
    újratelepítés a belépőket hozza, a `none`-ra visszaváltás elviszi őket; a `none` mellett a
    `--ci-agent-command` és a `--ci-agent-permissions` hiba."""
    from . import layout
    from .matrix import Combo
    problems = []
    root = project(ctx, conventions(pr="yes"))
    base = ["--sdd-mode", "centralized", "--git-provider", "github"]

    def inst(*args):
        return layout.install(Combo("claude", "hu", "hu"), root, extra_args=[*base, *args])

    def ci_files():
        return sorted(f.name for f in (root / ".ci").iterdir()) if (root / ".ci").is_dir() else []

    r = inst("--ci-agent", "none")
    if r.returncode != 0:
        return Result("fail", f"a `none` telepítés bukott (rc={r.returncode}): {(r.stdout + r.stderr)[-300:]}")
    if ci_files() != ["README.md"]:
        problems.append(f"none: a .ci/ tartalma {ci_files()} (várt: csak README.md)")
    readme = (root / ".ci" / "README.md").read_text(encoding="utf-8") if (root / ".ci" / "README.md").is_file() else ""
    for line in ('CI_AGENT="none"', 'CI_PROVIDER="github"'):
        if line not in readme.splitlines():
            problems.append(f"none: a .ci/README.md-ből hiányzik: {line}")
    gi = (root / ".gitignore").read_text(encoding="utf-8") if (root / ".gitignore").is_file() else ""
    if ".claude/" not in gi:
        problems.append("none: az ágens-fájlok nincsenek a .gitignore-ban (izolált út szerint kellene)")
    pg = ctx.run([sys.executable, str(ROOT / "prompts/scripts/install-helper.py"), "--print-git-provider",
                  str(root), "cursor"], cwd=root, stdin_devnull=True)
    if "ci=github ci_agent=none" not in (pg.stdout or ""):
        problems.append(f"none: a --print-git-provider nem a README-ből örököl: {(pg.stdout or '').strip()}")
    r = inst("--ci-agent", "claude-code")
    if r.returncode != 0 or "ci-run-skill.sh" not in ci_files():
        problems.append(f"claude-code: rc={r.returncode}, .ci/ = {ci_files()}")
    r = inst("--ci-agent", "none")
    if r.returncode != 0 or ci_files() != ["README.md"]:
        problems.append(f"vissza none-ra: rc={r.returncode}, .ci/ = {ci_files()} (várt: csak README.md)")
    for extra, want in ((["--ci-agent-command", "x {prompt}"], "--ci-agent-command only makes sense"),
                        (["--ci-agent-permissions", "rules"], "--ci-agent-permissions only makes sense")):
        r = inst("--ci-agent", "none", *extra)
        expect(r, 2, want, problems=problems, label=f"none + {extra[0]}")
    return done(ctx, problems)


# A CI-esetek régi segédei — a Sonar a plugin-modellben nem a `conventions.md`-é; a P12 írja át őket.
SCAN = "echo SCAN"
SONAR_ROW = ""
SONAR_ENV = ""


def sonar_conv(cycle=None, ci=None, sdd="isolated", old=False, static=""):
    return conventions().replace("**SDD mode:** isolated", f"**SDD mode:** {sdd}") + static


def _ce_setup(ctx, problems, name, conv, sonar_mode="local", install_args=()):
    """Egy központosított, telepített (`claude`, hu-hu) projekt a CI-belépő `--dry-run`-jához:
    (gyökér, PATH a hamis `podman` / `docker`-rel). A `conv` a `conventions.md` szövege, az
    `install_args` a telepítő további kapcsolói (pl. `--git-provider gitlab`)."""
    from . import layout
    from .matrix import Combo
    root = ctx.workdir / name
    root.mkdir(parents=True, exist_ok=True)
    (root / "conventions.md").write_text(conv, encoding="utf-8")
    (root / ".alespec-env").mkdir(exist_ok=True)
    (root / ".alespec-env" / "sonar.env").write_text(
        SONAR_ENV.replace("SONAR_MODE=local", "SONAR_MODE=" + sonar_mode), encoding="utf-8")
    (root / "specs").mkdir(parents=True, exist_ok=True)
    (root / "specs" / "roadmap.md").write_text("# Roadmap\n", encoding="utf-8")
    git(root, "init", "-q", "-b", "main")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    bare = ctx.workdir / f"{name}.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    git(root, "remote", "add", "origin", str(bare))
    git(root, "push", "-q", "origin", "main")
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    (root / "specs" / "cycle-01-x").mkdir(parents=True, exist_ok=True)
    (root / "specs" / "cycle-01-x" / "plan.md").write_text("# Terv\n", encoding="utf-8")
    res = layout.install(Combo("claude", "hu", "hu"), root,
                         extra_args=["--sdd-mode", "centralized", "--ci-agent", "claude-code", *install_args])
    if res.returncode != 0:
        problems.append(f"{name}: a telepítés bukott (rc={res.returncode})")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "keret")
    git(root, "push", "-q", "origin", "feature/cycle-01-x")
    bin_dir = ctx.workdir / f"{name}-bin"
    bin_dir.mkdir(exist_ok=True)
    for runner in ("podman", "docker"):
        f = bin_dir / runner
        f.write_text("#!/bin/sh\nexit 1\n", encoding="utf-8")
        f.chmod(0o755)
    return root, f"{bin_dir}{os.pathsep}{os.environ.get('PATH', '')}"


def _ce_run(ctx, root, path, *args, **extra):
    """A CI-belépő `--dry-run`-ja (a `CE-PRE` után kilép), a futtató titkai nélkül."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("SONAR_", "AS_"))}
    env.update(GIT_ENV, PATH=path, AS_HEAD_REF="feature/cycle-01-x", AS_BASE_REF="main",
               AS_PROVIDER="github", GH_TOKEN="t0", ANTHROPIC_API_KEY="t0", **extra)
    return ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), *args, "--dry-run"],
                   cwd=root, env=env, stdin_devnull=True, timeout=300)


def _ce_conv(cycle, ci):
    return (sonar_conv(cycle, ci, sdd="centralized", static=SONAR_ROW.format(cmd=SCAN))
            .replace("**PR submission:** no", "**PR submission:** yes"))


def _ce_instance(root, name, code, point, settings):
    """Egy plugin-példány a CI-esetekhez (`.alespec-plugins/<név>/config.json`)."""
    d = root / ".alespec-plugins" / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "config.json").write_text(json.dumps({"plugin": code, "enabled": True,
                                               "run": [{"point": point, "priority": 10}],
                                               "plugin_settings": settings}), encoding="utf-8")


CODES = str(ROOT / "prompts" / "plugins")


def _ci_pre_plugins(ctx):
    """A CI-belépő `CE-PRE`-je a plugin-példányokra (`plugin-run.py --preflight`): egy hiányzó
    titok (`JIRA_COMMENT_02_TOKEN`) a nevével és a teendővel az ágens indítása előtt megállít; a
    titokkal tovább; a modell nélkül nem ellenőrizhető `agent` példány kimarad. A mai jelölőn a
    formátum-próba `✓` sora is kiíródik."""
    problems = []
    conv = _ce_conv("none", "none")
    root, path = _ce_setup(ctx, problems, "ce-plugins", conv, "none")
    _ce_instance(root, "02-jira-comment", "jira", "after_merge",
                 {"operation": "comment", "base_url": "https://jira.example.test", "deployment": "datacenter",
                  "token_env": "JIRA_COMMENT_02_TOKEN"})
    _ce_instance(root, "03-acc", "agent", "validate_scan", {"subagent": "low"})
    r = _ce_run(ctx, root, path, AS_PR_ID="7", AS_PLUGIN_CODE_DIR=CODES)
    expect(r, 2, "JIRA_COMMENT_02_TOKEN", "03-acc (agent): kimarad", problems=problems, label="hiányzó titok")
    r = _ce_run(ctx, root, path, AS_PR_ID="7", AS_PLUGIN_CODE_DIR=CODES, JIRA_COMMENT_02_TOKEN="t0-token")
    expect(r, 0, "előellenőrzése rendben", "✓ a conventions.md formátuma:", problems=problems, label="titokkal")
    if "t0-token" in (r.stdout or "") + (r.stderr or ""):
        problems.append("a titok értéke a kimenetben")
    return done(ctx, problems)


def _ci_pre_points(ctx):
    """E10 — a review kör előellenőrzése (`ci-run-review-merge.sh`, `CE-PRE`) a saját pontjaira: az
    `implement_check` és a `before_merge` példányának `check`-je is lefut (a hiányzó program
    megállít), a `before_create_pr`-é nem; a `7`-es jelölőjű, statikus szakasz nélküli
    `conventions.md`-vel a `CE-PRE` zöld."""
    problems = []
    conv = _ce_conv("none", "none")
    if "Statikus és biztonsági" in conv:
        problems.append("a CI-esetek conventions.md-jében még áll a statikus szakasz")
    root, path = _ce_setup(ctx, problems, "ce-points", conv, "none")
    r = _ce_run(ctx, root, path, AS_PR_ID="7", AS_PLUGIN_CODE_DIR=CODES)
    expect(r, 0, "előellenőrzése rendben", problems=problems, label="7-es jelölő, statikus szakasz nélkül")
    _ce_instance(root, "04-pr-note", "command", "before_create_pr", {"cmd": "no-such-tool-t0 --x"})
    r = _ce_run(ctx, root, path, AS_PR_ID="7", AS_PLUGIN_CODE_DIR=CODES)
    expect(r, 0, problems=problems, label="a before_create_pr példánya nem a review köré")
    if "04-pr-note" in (r.stdout or "") + (r.stderr or ""):
        problems.append("a review kör előellenőrzése a before_create_pr példányát is nézte")
    for name, point in (("02-lint", "implement_check"), ("03-gate", "before_merge")):
        _ce_instance(root, name, "command", point, {"cmd": "no-such-tool-t0 --x"})
        r = _ce_run(ctx, root, path, AS_PR_ID="7", AS_PLUGIN_CODE_DIR=CODES)
        expect(r, 2, name, "no-such-tool-t0", problems=problems, label=f"{point} a CE-PRE-ben")
        (root / ".alespec-plugins" / name / "config.json").unlink()
        (root / ".alespec-plugins" / name).rmdir()
    return done(ctx, problems)


def _ci_before_merge(ctx):
    """E10 — a `before_merge` pont a CI-ben: a `--dry-run` nem hívja; a megállása (`exit 2`) a kör
    bukás-ágára visz (`ce_fail`: az `after_merge` `--stopped`-dal fut, a kör nem zöld), a fő ág
    behozása előtt; a script szövegében a CE9 után, a `ce4_merge_base` előtt áll."""
    problems = []
    conv = _ce_conv("none", "none") + MS.format(provider="GitHub", merge="merge commit")
    root, path = _ce_setup(ctx, problems, "ce-bm", conv, "none")
    stub = ROOT / "tests" / "tools"
    path = f"{stub}{os.pathsep}{path}"
    log = root / "after.log"
    gate = root / "gate.log"
    _ce_instance(root, "01-hook", "command", "after_merge", {"cmd": f"echo ran >> {log}"})
    _ce_instance(root, "02-gate", "command", "before_merge", {"cmd": f"echo gate >> {gate} && false"})
    genv = dict(os.environ, **GIT_ENV, PATH=path)
    subprocess.run([str(stub / "gh"), "pr", "create", "--base", "main", "--head", "feature/cycle-01-x",
                    "--title", "t", "--body", "b"], cwd=root, capture_output=True, text=True, env=genv)

    def run(*args):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("SONAR_", "AS_", "GH_STUB"))}
        env.update(GIT_ENV, PATH=path, AS_HEAD_REF="feature/cycle-01-x", AS_BASE_REF="main", AS_PROVIDER="github",
                   GH_TOKEN="t0", ANTHROPIC_API_KEY="t0", AS_PR_ID="1", AS_PLUGIN_CODE_DIR=CODES)
        return ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), *args], cwd=root, env=env,
                       stdin_devnull=True, timeout=300)

    r = run("--dry-run")
    if gate.exists():
        problems.append("a --dry-run a before_merge pontot is futtatta")
    head_before = git(root, "rev-parse", "HEAD").stdout.strip()
    r = run()
    expect(r, 2, "before_merge", problems=problems, label="a before_merge megállása")
    if not gate.exists():
        problems.append("a before_merge pont nem futott")
    lines = log.read_text().splitlines() if log.exists() else []
    if lines != ["ran"]:
        problems.append(f"a bukás-ágon az after_merge nem pontosan egyszer futott: {lines}")
    st_file = root / "specs/cycle-01-x/test-report/merge/plugins/after_merge/plugin-run.json"
    st = json.loads(st_file.read_text()) if st_file.is_file() else {}
    if not st.get("stopped"):
        problems.append(f"a bukás-ágon az after_merge nem --stopped: {st}")
    merged = git(root, "log", "--merges", "--oneline", f"{head_before}..HEAD").stdout.strip()
    if merged:
        problems.append(f"a before_merge megállása után a fő ág mégis bejött: {merged}")
    text = (root / ".ci" / "ci-run-review-merge.sh").read_text(encoding="utf-8")
    main_body = text[text.index("step 'CE9 — idempotencia'"):]
    if not re.search(r"esac\n\n\s*before_merge_point\n\s*ce4_merge_base\n", main_body):
        problems.append("a before_merge_point nem a CE9 után, közvetlenül a ce4_merge_base előtt áll")
    return done(ctx, problems)


def _ci_after_merge(ctx):
    """Az `after_merge` pont a CI-ben (a PR körének zárása, `--no-model`): a megállás ágán
    (`ce_fail`, az ágens előtti megálláskor is) **egyszer** fut, `--stopped`-dal; a `--dry-run`
    nem hívja; a CE9 ismételt futása (a zöld pipa már kint van) nem hívja; a zöld ágon a pipa és a
    roadmap-lezárás után, a `ce_done` előtt hívja (a script szövege); a pont mappája elrejti
    magát a git elől."""
    problems = []
    conv = _ce_conv("none", "none") + MS.format(provider="GitHub", merge="merge commit")
    root, path = _ce_setup(ctx, problems, "ce-am", conv, "none")
    stub = ROOT / "tests" / "tools"
    path = f"{stub}{os.pathsep}{path}"
    log = root / "after.log"
    _ce_instance(root, "01-hook", "command", "after_merge", {"cmd": f"echo ran >> {log}"})
    _ce_instance(root, "02-need", "webhook", "after_merge", {"format": "slack", "url_env": "TEAM_SLACK_02_WEBHOOK_URL"})
    genv = dict(os.environ, **GIT_ENV, PATH=path)
    subprocess.run([str(stub / "gh"), "pr", "create", "--base", "main", "--head", "feature/cycle-01-x",
                    "--title", "t", "--body", "b"], cwd=root, capture_output=True, text=True, env=genv)

    def run(*args):
        env = {k: v for k, v in os.environ.items() if not k.startswith(("SONAR_", "AS_", "GH_STUB"))}
        env.update(GIT_ENV, PATH=path, AS_HEAD_REF="feature/cycle-01-x", AS_BASE_REF="main", AS_PROVIDER="github",
                   GH_TOKEN="t0", ANTHROPIC_API_KEY="t0", AS_PR_ID="1", AS_PLUGIN_CODE_DIR=CODES)
        return ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), *args], cwd=root, env=env,
                       stdin_devnull=True, timeout=300)

    r = run("--dry-run")
    expect(r, 2, "TEAM_SLACK_02_WEBHOOK_URL", problems=problems, label="--dry-run")
    r = run()
    expect(r, 2, "TEAM_SLACK_02_WEBHOOK_URL", problems=problems, label="CE-PRE megállás")
    if log.exists():
        problems.append("--dry-run / CE-PRE: az after_merge lefutott (a CE-PRE megállása nem a ce_fail)")
    (root / ".alespec-plugins" / "02-need" / "config.json").unlink()
    (root / ".alespec-plugins" / "02-need").rmdir()
    fake = ctx.workdir / "fake-claude"
    fake.mkdir()
    (fake / "claude").write_text("#!/bin/sh\necho 'a hamis ágens hibával áll le' >&2\nexit 1\n", encoding="utf-8")
    (fake / "claude").chmod(0o755)
    path = f"{fake}{os.pathsep}{path}"
    r = run()
    if r.returncode == 0:
        problems.append("az ágens bukása után a kör nem állt meg")
    lines = log.read_text().splitlines() if log.exists() else []
    if lines != ["ran"]:
        problems.append(f"a megállás ágán az after_merge nem pontosan egyszer futott: {lines}")
    pdir = root / "specs/cycle-01-x/test-report/merge/plugins"
    if not (pdir / ".gitignore").is_file():
        problems.append("a pont mappája nem rejti el magát a git elől")
    st_file = pdir / "after_merge" / "plugin-run.json"
    st = json.loads(st_file.read_text()) if st_file.is_file() else {}
    if not st.get("stopped") or not st.get("no_model"):
        problems.append(f"a megállás ágán nem --stopped / --no-model: {st}")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    subprocess.run([str(stub / "gh"), "api", f"repos/{{owner}}/{{repo}}/statuses/{head}", "-f", "state=success",
                    "-f", "context=alespec/review-and-test-runner"], cwd=root, capture_output=True, text=True, env=genv)
    log.unlink(missing_ok=True)
    r = run()
    expect(r, 0, "CE9", problems=problems, label="CE9 ismételt futás")
    if log.exists():
        problems.append("CE9: az after_merge lefutott")
    text = (root / ".ci" / "ci-run-review-merge.sh").read_text(encoding="utf-8")
    tail = text[text.index("  ce7b_close_roadmap\n"):]
    if not re.search(r"ce7b_close_roadmap\n(?:.*\n){0,3}\s*after_merge_point\n\n\s*ce_done\n}", tail):
        problems.append("a zöld ágon az after_merge_point nem a roadmap-lezárás után, a ce_done előtt áll")
    return done(ctx, problems)


def set_marker(text, value):
    """A formátum-jelölő KIFEJEZETT értékre (a jelölő-sorra illesztve, nem a mai `MARKER`
    szövegének cseréjével — így egy későbbi jelölő-váltás után sem válik csendben zölddé)."""
    out, n = re.subn(r"(\*\*Konvenciók formátuma:\*\*)[ \t]*\d+", lambda m: f"{m.group(1)} {value}", text)
    assert n == 1, "a minta jelölő-sora nem található"
    return out


def _ci_pre_format(ctx):
    """A `CE-PRE` első próbája a `conventions.md` formátum-jelölője: régi (`2`-es, `3`-as) jelölőn a
    `--dry-run` és a `--local --dry-run` is `exit 2`-vel áll meg, a CI-re szabott szöveggel és
    a `frissítés` teendőjével — az ágens nem indul."""
    problems = []
    conv = _ce_conv("none — a felhasználó utasítása, 2026-10-14", "none")
    root, path = _ce_setup(ctx, problems, "ce-fmt", set_marker(conv, 2), "none")
    runs = [("CI, jelölő 2", (), {"AS_PR_ID": "7"}, 2), ("--local, jelölő 2", ("--local",), {}, 2),
            ("CI, jelölő 3", (), {"AS_PR_ID": "7"}, 3)]
    for label, args, extra, marker in runs:
        if marker == 3:
            (root / "conventions.md").write_text(set_marker(conv, 3), encoding="utf-8")
            git(root, "commit", "-q", "-am", "jelölő 3")
            git(root, "push", "-q", "origin", "feature/cycle-01-x")
        r = _ce_run(ctx, root, path, *args, **extra)
        expect(r, 2, "✗ a `conventions.md` régi formátumú", f"`{marker}`", "/as-project-setup frissítés",
               "push a PR ágára", problems=problems, label=label)
        text = (r.stdout or "") + (r.stderr or "")
        if "a fázis itt megáll" in text or "egy táblában mutatom" in text:
            problems.append(f"{label}: a helyi skillnek szóló szöveg került a CI-naplóba")
    return done(ctx, problems)


def _mac_format_only(ctx):
    """`--format-only`: önálló mód, kivétel nélkül csak a jelölő — régi (`2`, `3`, `4`, `5`, `6`) `exit 1` a
    CI-re szabott szöveggel, a mai (`8`) `exit 0` és a jelölő értéke, előrement fő ág és `undecided`
    mező mellett is; `conventions.md` nélkül `exit 2`."""
    problems = []
    base = conventions(pr="undecided")
    root = project(ctx, set_marker(base, 2), remote=True, branch="feature/cycle-01-x")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "régi formátumú", "`2`", "/as-project-setup frissítés", problems=problems, label="jelölő 2")
    if "a fázis itt megáll" in (r.stdout or ""):
        problems.append("jelölő 2: a helyi skillnek szóló szöveg")
    (root / "conventions.md").write_text(set_marker(base, 3), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "régi formátumú", "`3`", "/as-project-setup frissítés", problems=problems, label="jelölő 3")
    (root / "conventions.md").write_text(set_marker(base, 4), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "régi formátumú", "`4`", "/as-project-setup frissítés", problems=problems, label="jelölő 4")
    (root / "conventions.md").write_text(set_marker(base, 5), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "régi formátumú", "`5`", "/as-project-setup frissítés", problems=problems, label="jelölő 5")
    (root / "conventions.md").write_text(set_marker(base, 6), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "régi formátumú", "`6`", "/as-project-setup frissítés", problems=problems, label="jelölő 6")
    (root / "conventions.md").write_text(set_marker(base, 7), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "régi formátumú", "`7`", "/as-project-setup frissítés", problems=problems, label="jelölő 7")
    (root / "conventions.md").write_text(set_marker(base, 8), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "régi formátumú", "`8`", "/as-project-setup frissítés", problems=problems, label="jelölő 8")
    (root / "conventions.md").write_text(set_marker(base, 9), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 1, "régi formátumú", "`9`", "/as-project-setup frissítés", problems=problems, label="jelölő 9")
    (root / "conventions.md").write_text(set_marker(base, 10), encoding="utf-8")
    git(root, "switch", "-q", "main")
    git(root, "commit", "-q", "--allow-empty", "-m", "előre")
    git(root, "push", "-q", "origin", "main")
    git(root, "switch", "-q", "feature/cycle-01-x")
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 0, "10", problems=problems, label="jelölő 10, előrement fő ág, undecided mező")
    (root / "conventions.md").unlink()
    r = script(ctx, "main-ahead-check.py", "--format-only", cwd=root)
    expect(r, 2, "conventions.md", problems=problems, label="conventions.md nélkül")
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

# ── a hibajavító ciklus alsorszáma (`cycle_ids`, `cycle-open.py --bugfix [--before NN]`) ──

SUB_PROBE = r"""
import importlib.util, json, os, sys
sys.path.insert(0, sys.argv[1])
def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), os.path.join(sys.argv[1], name + ".py"))
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
fails = []
def check(label, got, want):
    if got != want:
        fails.append(f"{label}: {got!r} (várt {want!r})")
"""


def _sub_probe(ctx, code, cwd=None):
    """Egy script függvényei közvetlenül (a forrás nyelvi táblájával): a `check(címke, kapott, várt)`
    hívások eltérései a problémák."""
    r = ctx.run([sys.executable, "-c", SUB_PROBE + code + "\nprint(json.dumps(fails))", str(SCRIPTS)],
                cwd=cwd or ctx.workdir, stdin_devnull=True, timeout=120)
    try:
        return json.loads((r.stdout or "").strip().splitlines()[-1])
    except (ValueError, IndexError):
        return [f"a próba nem futott: rc={r.returncode} — {(r.stderr or '').strip()[-400:]}"]


def sub_block(cid, title, done=False, pre="—"):
    return (f"## Cycle {cid} — {title} (bugfix){' ✅' if done else ''}\n\n**Viselkedés:** {title}.\n\n"
            f"**Előfeltétel:** {pre}\n\n---\n\n")


def _cid_parse_sort(ctx):
    """`cycle_ids`: a számsor rendezése (`11` < `11.1` < `11.2` < `12`), a kiírás (`05.1`), a mappa- és
    az ágnév olvasása (`specs/cycle-12.1_bugfix_x/…` → `12.1`, a `cycle-12.md` a `12`), a címsor pontos
    illesztése (a `12` nem egyezik a `12.1`-re, és fordítva)."""
    code = """
c = load("cycle_ids")
check("rendezés", sorted([(12,), (11, 2), (11,), (11, 1)]), [(11,), (11, 1), (11, 2), (12,)])
check("kiírás", [c.fmt((5, 1)), c.fmt((12,)), c.ident((12, 1))], ["05.1", "12", "cycle-12.1"])
check("olvasás", [c.parse("specs/cycle-12.1_bugfix_x/plan.md"), c.parse("feature/ABC-1-cycle-12-x"), c.parse("cycle-12.md")],
      [(12, 1), (12,), (12,)])
check("címsor", [c.heading_id("## Cycle 12.1 — x (bugfix) ✅"), c.heading_matches("## Cycle 12 — x ✅", (12, 1)),
                 c.heading_matches("## Cycle 12.1 — x", (12,)), c.heading_matches("## Ciklus 12.1 — x", (12, 1))],
      [(12, 1), False, False, True])
"""
    return done(ctx, _sub_probe(ctx, code))


def _cid_split(ctx):
    """`cycle_ids.split`: az új (`cycle-12.1_bugfix_quick-flow_x`), a régi (`cycle-34_quick-flow_bugfix-for-32_x`)
    és a teljes flow (`cycle-03-login`) neve; egy teljes flow-s hibajavító ciklus `quick-flow-…` kezdetű
    neve (`cycle-14_bugfix_quick-flow-ui`) nem bomlik flow-tagra; egy normál quick-flow ciklus `bugfix-…`
    kezdetű neve nem hibajavító ciklus."""
    code = """
c = load("cycle_ids")
def sp(n):
    x = c.split(n); return (x["id"], x["bugfix"], x["quick_flow"], x["slug"], x["ident"]) if x else None
check("új", sp("cycle-12.1_bugfix_quick-flow_x"), ((12, 1), True, True, "x", "cycle-12.1_bugfix_quick-flow"))
check("új teljes", sp("cycle-12.1_bugfix_x"), ((12, 1), True, False, "x", "cycle-12.1_bugfix"))
check("régi", sp("cycle-34_quick-flow_bugfix-for-32_x"), ((34,), True, True, "x", "cycle-34_quick-flow_bugfix-for-32"))
check("teljes flow", sp("cycle-03-login"), ((3,), False, False, "login", "cycle-03"))
check("quick-flow- név", sp("cycle-14_bugfix_quick-flow-ui"), ((14,), True, False, "quick-flow-ui", "cycle-14_bugfix"))
check("bugfix- név", sp("cycle-05_quick-flow_bugfix-login"), ((5,), False, True, "bugfix-login", "cycle-05_quick-flow"))
check("új mappanév", [c.folder((12, 1), "x", bugfix=True), c.folder((14,), "x", True, True), c.folder((3,), "a")],
      ["cycle-12.1_bugfix_x", "cycle-14_bugfix_quick-flow_x", "cycle-03-a"])
"""
    return done(ctx, _sub_probe(ctx, code))


def _sub_root(ctx, blocks, folders=(), branches=(), on_main_folders=True, remote=False):
    """Egy projekt a roadmappal (`blocks`), a fő ágon a `folders` mappáival; a `branches` ({ág: mappa})
    a fő ágról nyílik, a saját mappájával (és a távolira is felkerül, ha `remote`)."""
    root = rm_project(ctx, rm_text(*blocks), folders if on_main_folders else ())
    if remote:
        bare = ctx.workdir / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
        git(root, "remote", "add", "origin", str(bare))
        git(root, "push", "-q", "origin", "main")
    for b, folder in branches:
        git(root, "switch", "-q", "-c", b, "main")
        if folder:
            (root / "specs" / folder).mkdir(parents=True, exist_ok=True)
            (root / "specs" / folder / "spec.md").write_text("# Spec\n", encoding="utf-8")
            git(root, "add", "-A")
        git(root, "commit", "-q", "--allow-empty", "-m", f"{b}: 01")
        if remote:
            git(root, "push", "-q", "origin", b)
        git(root, "switch", "-q", "main")
    return root


def _co_bugfix_no_running(ctx):
    """Futó ciklus nélkül `--create x --bugfix` → `cycle-14_bugfix_x`, a következő egész szám; a tervezett
    `14` mögé tolódik (`15`); a név nem tartalmaz `bugfix-for`-t."""
    root = _sub_root(ctx, [rm_block(13, "Tizenhárom", True), rm_block(14, "Terv")],
                     [f"cycle-{n:02d}-c{n}" for n in range(1, 14)])
    r, d = _co(ctx, root, "--create", "x", "--bugfix")
    problems = []
    if (r.returncode != 0 or d.get("folder") != "specs/cycle-14_bugfix_x" or d.get("number") != 14
            or d.get("renumbered") != [{"from": 14, "to": 15, "title": "## Cycle 14 — Terv"}] or "bugfix-for" in str(d)):
        problems.append(f"futó nélkül: rc={r.returncode} {d}")
    return done(ctx, problems)


def _co_bugfix_before_running(ctx):
    """Futó 13 (ág), lezárt 12, tervezett 14: `--bugfix --before 13` → `cycle-12.1_bugfix_x`, a roadmap
    tervezett tételei nem tolódnak, a bejegyzés helye a `13` címsora előtt; az ág `feature/cycle-12.1_bugfix_x`;
    utána a következő `12.2`."""
    root = _sub_root(ctx, [rm_block(12, "Lezárt", True), rm_block(13, "Fut"), rm_block(14, "Terv")],
                     [f"cycle-{n:02d}-c{n}" for n in range(1, 13)], branches=[("feature/cycle-13-fut", "cycle-13-fut")])
    before = (root / "specs/roadmap.md").read_text()
    problems = []
    r, d = _co(ctx, root, "--create", "x", "--bugfix", "--before", "13")
    if (r.returncode != 0 or d.get("folder") != "specs/cycle-12.1_bugfix_x" or d.get("number") != "12.1"
            or d.get("branch") != "feature/cycle-12.1_bugfix_x" or d.get("renumbered") != []
            or "Cycle 13 — Fut" not in (d.get("roadmap_insert_before") or "")):
        problems.append(f"a futó elé: rc={r.returncode} {d}")
    if (root / "specs/roadmap.md").read_text() != before:
        problems.append("a futó elé: a roadmap megváltozott (a tervezettek nem tolódhatnak)")
    git(root, "switch", "-q", "main")
    r, d = _co(ctx, root, "--create", "y", "--bugfix", "--before", "13", "--dry-run")
    if r.returncode != 0 or d.get("folder") != "specs/cycle-12.2_bugfix_y":
        problems.append(f"a következő alsorszám: rc={r.returncode} {d}")
    return done(ctx, problems)


def _co_bugfix_before_merged_sub(ctx):
    """Beolvadt `12.1` (mappa a fő ágon, lezárt címsor) és felfüggesztett 13 mellett a következő `12.2`."""
    root = _sub_root(ctx, [rm_block(12, "Lezárt", True), sub_block("12.1", "Javítás", True), rm_block(13, "Fut")],
                     [f"cycle-{n:02d}-c{n}" for n in range(1, 13)] + ["cycle-12.1_bugfix_a"],
                     branches=[("feature/cycle-13-fut", "cycle-13-fut")])
    r, d = _co(ctx, root, "--create", "b", "--bugfix", "--before", "13", "--dry-run")
    return done(ctx, [] if r.returncode == 0 and d.get("folder") == "specs/cycle-12.2_bugfix_b"
                else [f"beolvadt 12.1 mellett: rc={r.returncode} {d}"])


def _co_bugfix_before_first(ctx):
    """A futó ciklus a `01`: az alap `0` → `cycle-00.1_bugfix_x`."""
    root = _sub_root(ctx, [rm_block(1, "Egy")], branches=[("feature/cycle-01-egy", "cycle-01-egy")])
    r, d = _co(ctx, root, "--create", "x", "--bugfix", "--before", "01", "--dry-run")
    return done(ctx, [] if r.returncode == 0 and d.get("folder") == "specs/cycle-00.1_bugfix_x"
                else [f"a 01 elé: rc={r.returncode} {d}"])


def _co_bugfix_padding(ctx):
    """Az egész rész kétjegyű, mint ma: lezárt 05, futó 06 → `cycle-05.1_bugfix_x`."""
    root = _sub_root(ctx, [rm_block(5, "Öt", True), rm_block(6, "Hat")], [f"cycle-{n:02d}-c{n}" for n in range(1, 6)],
                     branches=[("feature/cycle-06-hat", "cycle-06-hat")])
    r, d = _co(ctx, root, "--create", "x", "--bugfix", "--before", "6", "--dry-run")
    return done(ctx, [] if r.returncode == 0 and d.get("folder") == "specs/cycle-05.1_bugfix_x"
                else [f"kétjegyű egész rész: rc={r.returncode} {d}"])


def _co_bugfix_before_bugfix(ctx):
    """Futó hibajavító ciklust másik nem előzhet meg: `--before 12.1`, egy `cycle-14_bugfix_x` mappájú és egy
    régi `cycle-34_bugfix-for-32_x` ágú ciklus elé `exit 2`, a hibajavító út javaslatával; a `--before` a
    `--bugfix` nélkül is `exit 2`."""
    root = _sub_root(ctx, [rm_block(13, "Tizenhárom", True), rm_block(14, "Fut")],
                     [f"cycle-{n:02d}-c{n}" for n in range(1, 14)] + ["cycle-14_bugfix_x"],
                     branches=[("feature/cycle-34_bugfix-for-32_x", None)])
    problems = []
    for nn, label in (("12.1", "alsorszám"), ("14", "új bugfix-név"), ("34", "régi bugfix-for név")):
        r, d = _co(ctx, root, "--create", "y", "--bugfix", "--before", nn)
        if r.returncode != 2 or "/as-report-bug" not in d.get("error", ""):
            problems.append(f"{label}: rc={r.returncode} {d}")
    r, d = _co(ctx, root, "--create", "y", "--before", "14")
    if r.returncode != 2 or "--bugfix" not in d.get("error", ""):
        problems.append(f"--bugfix nélkül: rc={r.returncode} {d}")
    return done(ctx, problems)


def _co_list_open_subcycle(ctx):
    """`--list-open` `<jira>`-előtagú ágsablonnal: a beolvadt `cycle-12-a` mappa mellett a nyitott
    `feature/ABC-1-cycle-12.1_bugfix_x` ág a SAJÁT mappáját kapja (nem a `12`-esét), `bugfix: true`; a
    felfüggesztett 13 `suspended: true`."""
    conv = conventions().replace("`feature/cycle-NN-<name>`", "`feature/<jira>-cycle-NN-<name>`")
    root = project(ctx, conv, files={"specs/roadmap.md": rm_text(rm_block(12, "A", True), rm_block(13, "B")),
                                     "specs/cycle-12-a/spec.md": "# Spec\n"})
    for b, folder, extra in (("feature/ABC-1-cycle-12.1_bugfix_x", "cycle-12.1_bugfix_x", {}),
                             ("feature/ABC-2-cycle-13-b", "cycle-13-b", {"suspended.md": "# felfüggesztve\n"})):
        git(root, "switch", "-q", "-c", b, "main")
        (root / "specs" / folder).mkdir(parents=True)
        (root / "specs" / folder / "spec.md").write_text("# Spec\n", encoding="utf-8")
        for name, text in extra.items():
            (root / "specs" / folder / name).write_text(text, encoding="utf-8")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", f"{b}: 02")
        git(root, "switch", "-q", "main")
    r, d = _co(ctx, root, "--list-open")
    items = {i["branch"]: i for i in d.get("open", [])}
    problems = []
    sub = items.get("feature/ABC-1-cycle-12.1_bugfix_x") or {}
    if sub.get("folder") != "specs/cycle-12.1_bugfix_x" or sub.get("bugfix") is not True or sub.get("id") != "12.1":
        problems.append(f"a 12.1 ág: {sub}")
    if (items.get("feature/ABC-2-cycle-13-b") or {}).get("suspended") is not True:
        problems.append(f"a felfüggesztett 13: {items.get('feature/ABC-2-cycle-13-b')}")
    return done(ctx, problems)


def _co_bugfix_quick_flow_name(ctx):
    """`--bugfix --flow quick-flow` → `cycle-14_bugfix_quick-flow_x` (a flow-tag a `bugfix` után)."""
    root = _sub_root(ctx, [rm_block(13, "Tizenhárom", True)], [f"cycle-{n:02d}-c{n}" for n in range(1, 14)])
    r, d = _co(ctx, root, "--create", "x", "--bugfix", "--flow", "quick-flow", "--dry-run")
    return done(ctx, [] if r.returncode == 0 and d.get("folder") == "specs/cycle-14_bugfix_quick-flow_x"
                and d.get("branch") == "feature/cycle-14_bugfix_quick-flow_x"
                else [f"quick-flow név: rc={r.returncode} {d}"])


def _co_check_roadmap_subcycle(ctx):
    """A roadmap invariánsa az alsorszámmal: `12 ✅`, `12.1 ✅` (hibajavító), tervezett `13`, egy `Cycle 12.1`
    hivatkozással → `--check-roadmap` `exit 0` (nem dupla szám, nem lyuk, nem lógó hivatkozás); utána egy új
    `--create` zöld: az új ciklus `13`, a tervezett `14`-re tolódik, a `12.1` a helyén marad."""
    root = _sub_root(ctx, [rm_block(12, "A", True), sub_block("12.1", "Javítás", True), rm_block(13, "B", pre="Cycle 12.1")],
                     [f"cycle-{n:02d}-c{n}" for n in range(1, 13)] + ["cycle-12.1_bugfix_a"])
    problems = []
    r = script(ctx, "cycle-open.py", "--check-roadmap", cwd=root)
    expect(r, 0, problems=problems, label="--check-roadmap")
    r, d = _co(ctx, root, "--create", "uj")
    heads = rm_heads(root)
    if (r.returncode != 0 or d.get("number") != 13 or [h.split(" — ")[0] for h in heads]
            != ["## Cycle 12", "## Cycle 12.1", "## Cycle 14"] or "Cycle 12.1" not in (root / "specs/roadmap.md").read_text()):
        problems.append(f"--create: rc={r.returncode} {heads} {d}")
    return done(ctx, problems)


def _co_abandon_subcycle(ctx):
    """`--abandon 12.1`: a hibajavító ciklus bejegyzése a törölt szakaszba kerül, a tervezett tételek nem
    tolódnak, a helyi ága törlődik."""
    root = _sub_root(ctx, [rm_block(12, "A", True), sub_block("12.1", "Javítás"), rm_block(13, "Fut")],
                     [f"cycle-{n:02d}-c{n}" for n in range(1, 13)],
                     branches=[("feature/cycle-12.1_bugfix_x", "cycle-12.1_bugfix_x"), ("feature/cycle-13-fut", "cycle-13-fut")])
    r, d = _co(ctx, root, "--abandon", "12.1", "--reason", "nem kell")
    problems = []
    text = (root / "specs/roadmap.md").read_text()
    if (r.returncode != 0 or "feature/cycle-12.1_bugfix_x" not in d.get("local_deleted", [])
            or "Javítás (bugfix) — DELETED" not in text or "## Cycle 13 — Fut" not in text or d.get("renumbered")):
        problems.append(f"--abandon 12.1: rc={r.returncode} {d} — {text[-400:]}")
    return done(ctx, problems)


def _co_branch_ref_format(ctx):
    """Az alsorszámos ágnév érvényes git-ref (`git check-ref-format --branch`), a `<jira>`-előtagú sablonnal is."""
    problems = []
    for b in ("feature/cycle-12.1_bugfix_x", "feature/ABC-1-cycle-05.1_bugfix_quick-flow_y"):
        r = git(ctx.workdir, "check-ref-format", "--branch", b)
        if r.returncode != 0:
            problems.append(f"érvénytelen ref: {b}")
    return done(ctx, problems)


def _co_qf_running_cycle(ctx):
    """A quick-flow-őr: aktív nyitott ciklus (`feature/cycle-13-fut`) mellett a `--create uj --flow quick-flow`
    és a `--next --flow quick-flow` `exit 2` (az ág, a `/as-report-bug`, a `blocked_by`; mappa és ág nem jön
    létre); nem áll meg a `--bugfix` nyitáson, csak felfüggesztett ciklus mellett, egy meglévő quick-flow mappa
    folytatásán, a `--flow` nélküli `--create`-en és a `--flow` nélküli `--next`-en; a HEAD ágán álló hibajavító
    quick-flow ciklus a saját ciklus (nem állít meg), egy másik aktív, teljes flow-s ciklus mellette igen."""
    blocks = [rm_block(12, "Lezárt", True), rm_block(13, "Fut")]
    folders = [f"cycle-{n:02d}-c{n}" for n in range(1, 13)]
    run = "feature/cycle-13-fut"
    root = _sub_root(ctx, blocks, folders, branches=[(run, "cycle-13-fut")])
    problems = []
    r, d = _co(ctx, root, "--create", "uj", "--flow", "quick-flow")
    if r.returncode != 2 or run not in d.get("error", "") or "/as-report-bug" not in d.get("error", ""):
        problems.append(f"1. --create --flow quick-flow aktív ciklus mellett: rc={r.returncode} {d}")
    if (root / "specs/cycle-14_quick-flow_uj").exists() or git(root, "rev-parse", "--verify", "--quiet",
                                                                  "refs/heads/feature/cycle-14_quick-flow_uj").returncode == 0:
        problems.append("1. a megállás után mappa vagy ág jött létre")
    r = script(ctx, "cycle-open.py", "--create", "uj", "--flow", "quick-flow", cwd=root)
    expect(r, 2, run, "/as-report-bug", problems=problems, label="1. szöveges kimenet")
    r, d = _co(ctx, root, "--next", "--flow", "quick-flow")
    if r.returncode != 2 or [b.get("branch") for b in d.get("blocked_by", [])] != [run] \
            or (d.get("blocked_by") or [{}])[0].get("folder") != "specs/cycle-13-fut":
        problems.append(f"2. --next --flow quick-flow: rc={r.returncode} {d}")
    r, d = _co(ctx, root, "--next")
    if r.returncode != 0 or d.get("next") != 14:
        problems.append(f"2. --next --flow nélkül: rc={r.returncode} {d}")
    r, d = _co(ctx, root, "--create", "uj", "--bugfix", "--before", "13", "--flow", "quick-flow", "--dry-run")
    if r.returncode != 0 or d.get("folder") != "specs/cycle-12.1_bugfix_quick-flow_uj":
        problems.append(f"3. --bugfix nyitás: rc={r.returncode} {d}")
    r, d = _co(ctx, root, "--create", "uj", "--dry-run")
    if r.returncode != 0 or d.get("folder") != "specs/cycle-14-uj":
        problems.append(f"6. --create --flow nélkül (tervezési ablak): rc={r.returncode} {d}")
    (root / "specs/cycle-10_quick-flow_kesz").mkdir(parents=True)
    r, d = _co(ctx, root, "--create", "cycle-10_quick-flow_kesz", "--flow", "quick-flow")
    if r.returncode != 0 or d.get("branch") != "feature/cycle-10_quick-flow_kesz":
        problems.append(f"5. meglévő quick-flow mappa folytatása: rc={r.returncode} {d}")
    # 4. csak felfüggesztett nyitott ciklus (a `_sub_root` mindig a `proj` mappába épít)
    root.rename(ctx.workdir / "proj-running")
    root2 = _sub_root(ctx, blocks, folders)
    git(root2, "switch", "-q", "-c", run)
    (root2 / "specs/cycle-13-fut").mkdir(parents=True)
    (root2 / "specs/cycle-13-fut/suspended.md").write_text("# felfüggesztve\n", encoding="utf-8")
    git(root2, "add", "-A")
    git(root2, "commit", "-q", "-m", "cycle-13: felfüggesztve")
    git(root2, "switch", "-q", "main")
    r, d = _co(ctx, root2, "--create", "uj", "--flow", "quick-flow")
    if r.returncode != 0 or d.get("folder") != "specs/cycle-14_quick-flow_uj":
        problems.append(f"4. csak felfüggesztett ciklus mellett: rc={r.returncode} {d}")
    # 7. a saját hibajavító quick-flow ciklus ágán
    root2.rename(ctx.workdir / "proj-suspended")
    own = "feature/cycle-12.1_bugfix_quick-flow_x"
    root3 = _sub_root(ctx, blocks, folders, branches=[(own, "cycle-12.1_bugfix_quick-flow_x")])
    git(root3, "switch", "-q", own)
    r, d = _co(ctx, root3, "--next", "--flow", "quick-flow")
    if r.returncode != 0:
        problems.append(f"7. a saját hibajavító quick-flow ágán: rc={r.returncode} {d}")
    git(root3, "switch", "-q", "-c", run, "main")
    (root3 / "specs/cycle-13-fut").mkdir(parents=True)
    (root3 / "specs/cycle-13-fut/spec.md").write_text("# Spec\n", encoding="utf-8")
    git(root3, "add", "-A")
    git(root3, "commit", "-q", "-m", "cycle-13: 01")
    git(root3, "switch", "-q", own)
    r, d = _co(ctx, root3, "--next", "--flow", "quick-flow")
    if r.returncode != 2 or [b.get("branch") for b in d.get("blocked_by", [])] != [run]:
        problems.append(f"7. mellette egy aktív teljes flow-s ciklus: rc={r.returncode} {d}")
    return done(ctx, problems)


def _orphan_root(ctx, tag, extra=None, ignore=("coverage/",)):
    """A #14 helyzete egy eldobható tárolóban: a `feature/cycle-05-x` ágon commitolt `specs/cycle-05-x/`, a
    lemezen a gitignore-olt futási termékei (`test-report/coverage/index.html`, a magát rejtő
    `analyze/slices/`) és az `extra` ({út: tartalom}) fájlok; a `HEAD` a fő ág. A `proj` mappa a `tag`
    nevet kapja (a `project` mindig a `proj`-ba épít)."""
    root = project(ctx, conventions(), files={"specs/roadmap.md": rm_text(rm_block(4, "Négy", True), rm_block(5, "X")),
                                              "specs/cycle-04-negy/spec.md": "# Spec\n",
                                              ".gitignore": "".join(f"{p}\n" for p in ignore)})
    git(root, "switch", "-q", "-c", "feature/cycle-05-x")
    cyc = root / "specs/cycle-05-x"
    cyc.mkdir(parents=True)
    (cyc / "spec.md").write_text("# Spec\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-05: 01")
    (cyc / "test-report/coverage").mkdir(parents=True)
    (cyc / "test-report/coverage/index.html").write_text("<html></html>\n", encoding="utf-8")
    (cyc / "analyze/slices").mkdir(parents=True)
    (cyc / "analyze/slices/.gitignore").write_text("*\n", encoding="utf-8")
    (cyc / "analyze/slices/s1.md").write_text("# s1\n", encoding="utf-8")
    for rel, text in (extra or {}).items():
        (cyc / rel).parent.mkdir(parents=True, exist_ok=True)
        (cyc / rel).write_text(text, encoding="utf-8")
    git(root, "switch", "-q", "main")
    return root.rename(ctx.workdir / tag)


def _orphan_files(root):
    cyc = root / "specs/cycle-05-x"
    return sorted(str(p.relative_to(cyc)) for p in cyc.rglob("*")) if cyc.exists() else []


def _co_orphan_cycle_folder(ctx):
    """Az árva ciklusmappa (#14): a fő ágra visszaváltva a `specs/cycle-05-x/` csak a keret gitignore-olt
    futási termékeivel áll a lemezen → a `--create uj --bugfix` az ágváltás előtt teljesen eltakarítja (a
    szöveges kimenetben a mappa, a `--json`-ban az `orphans_cleaned`; a saját ágán a követett tartalma
    változatlan); egy nem követett, nem gitignore-olt és egy a két mappán kívüli gitignore-olt fájlnál
    `exit 1`, semmi nem törlődik; a `--dry-run` nem töröl, a `--json` megnevezi (`orphans_to_clean`,
    `orphans_blocking`); a folytatott ciklus saját mappáját és a saját ágán álló folytatást nem bántja; a
    quick-flow-őr megállása és a small-change út `co_small_change_exists` megállása előtt nem töröl; a
    rendszer-metaadat fájlok (`.DS_Store`) törölhetők."""
    problems = []
    tracked = ["specs/cycle-05-x/spec.md"]
    # 1. csak futási termékek → eltakarítva (szöveges és --json kimenet)
    root = _orphan_root(ctx, "p1")
    r = script(ctx, "cycle-open.py", "--create", "uj", "--bugfix", cwd=root)
    expect(r, 0, "specs/cycle-05-x", problems=problems, label="1. szöveges kimenet")
    if (root / "specs/cycle-05-x").exists():
        problems.append(f"1. a mappa a lemezen maradt: {_orphan_files(root)}")
    on_branch = git(root, "ls-tree", "-r", "--name-only", "feature/cycle-05-x", "specs/cycle-05-x").stdout.split()
    if on_branch != tracked:
        problems.append(f"1. a cycle-05 ágán a commitolt tartalom megváltozott: {on_branch}")
    root = _orphan_root(ctx, "p1j")
    r, d = _co(ctx, root, "--create", "uj", "--bugfix")
    if r.returncode != 0 or d.get("orphans_cleaned") != ["specs/cycle-05-x"] or (root / "specs/cycle-05-x").exists():
        problems.append(f"1. --json: rc={r.returncode} {d.get('orphans_cleaned')} {_orphan_files(root)}")
    if "specs/cycle-05-x/spec.md" not in git(root, "ls-tree", "-r", "--name-only", "feature/cycle-05-x").stdout.split():
        problems.append("1. a cycle-05 ágán a commitolt spec.md hiányzik")
    # 2. nem gitignore-olt, nem követett fájl → exit 1, semmi nem törlődik; 4b. --dry-run megnevezi
    root = _orphan_root(ctx, "p2", extra={"jegyzet.md": "# jegyzet\n"})
    before = _orphan_files(root)
    r, d = _co(ctx, root, "--create", "uj", "--bugfix", "--dry-run")
    blocking = d.get("orphans_blocking") or [{}]
    if r.returncode != 0 or blocking[0].get("folder") != "specs/cycle-05-x" \
            or "specs/cycle-05-x/jegyzet.md" not in blocking[0].get("files", []) or _orphan_files(root) != before:
        problems.append(f"4. --dry-run a nem követett fájllal: rc={r.returncode} {d}")
    r = script(ctx, "cycle-open.py", "--create", "uj", "--bugfix", cwd=root)
    expect(r, 1, "jegyzet.md", problems=problems, label="2. nem követett fájl")
    if _orphan_files(root) != before or git(root, "branch", "--show-current").stdout.strip() != "main":
        problems.append(f"2. törlődött vagy ágat váltott: {_orphan_files(root)}")
    # 3. a két mappán kívüli gitignore-olt fájl → exit 1, semmi nem törlődik
    root = _orphan_root(ctx, "p3", extra={"jegyzet.local.md": "# helyi\n"}, ignore=("coverage/", "*.local.md"))
    before = _orphan_files(root)
    r = script(ctx, "cycle-open.py", "--create", "uj", "--bugfix", cwd=root)
    expect(r, 1, "jegyzet.local.md", problems=problems, label="3. gitignore-olt fájl a két mappán kívül")
    if _orphan_files(root) != before:
        problems.append(f"3. törlődött: {_orphan_files(root)}")
    # 4. --dry-run → a mappa megmarad, az orphans_to_clean megnevezi
    root = _orphan_root(ctx, "p4")
    before = _orphan_files(root)
    r, d = _co(ctx, root, "--create", "uj", "--bugfix", "--dry-run")
    if r.returncode != 0 or d.get("orphans_to_clean") != ["specs/cycle-05-x"] or _orphan_files(root) != before:
        problems.append(f"4. --dry-run: rc={r.returncode} {d}")
    # 6. a quick-flow-őr (a cycle-05 aktív nyitott ciklus) megáll → az árva mappa megmarad
    r, d = _co(ctx, root, "--create", "uj", "--flow", "quick-flow")
    if r.returncode != 2 or _orphan_files(root) != before:
        problems.append(f"6. a quick-flow-őr mellett: rc={r.returncode} {_orphan_files(root)}")
    # 7. small-change út: létező ágnév → exit 1, az árva megmarad; új ágnév → eltakarítva
    git(root, "branch", "-q", "feature/small-change-x")
    r, d = _co(ctx, root, "--create", "x", "--flow", "small-change")
    if r.returncode != 1 or _orphan_files(root) != before:
        problems.append(f"7. small-change létező ággal: rc={r.returncode} {_orphan_files(root)}")
    r, d = _co(ctx, root, "--create", "y", "--flow", "small-change")
    if r.returncode != 0 or d.get("orphans_cleaned") != ["specs/cycle-05-x"] or (root / "specs/cycle-05-x").exists():
        problems.append(f"7. small-change új ággal: rc={r.returncode} {d}")
    # 5. a folytatott ciklus saját mappája (`existing`) és a saját ágán álló folytatás (`resumed`)
    root = _orphan_root(ctx, "p5")
    before = _orphan_files(root)
    r, d = _co(ctx, root, "--create", "cycle-05-x")
    if r.returncode != 0 or not set(before) <= set(_orphan_files(root)) or d.get("orphans_cleaned"):
        problems.append(f"5. a saját mappa (existing): rc={r.returncode} {d} {_orphan_files(root)}")
    git(root, "switch", "-q", "-c", "feature/cycle-06-y", "main")
    (root / "specs/cycle-06-y").mkdir(parents=True)
    (root / "specs/cycle-06-y/spec.md").write_text("# Spec\n", encoding="utf-8")
    git(root, "add", "specs/cycle-06-y")
    git(root, "commit", "-q", "-m", "cycle-06: 01")
    (root / "specs/cycle-06-y/coverage").mkdir()
    (root / "specs/cycle-06-y/coverage/i.html").write_text("x\n", encoding="utf-8")
    git(root, "switch", "-q", "feature/cycle-05-x")
    r, d = _co(ctx, root, "--create", "cycle-05-x")
    if r.returncode != 0 or not d.get("resumed") or not (root / "specs/cycle-06-y/coverage/i.html").exists() \
            or d.get("orphans_cleaned") or d.get("orphans_blocking"):
        problems.append(f"5. a saját ágán (resumed) az árva cycle-06 mellett: rc={r.returncode} {d}")
    # 8. rendszer-metaadat fájlok (`.DS_Store`) a gyökérben és az `analyze/`-ban → törölhetők
    root = _orphan_root(ctx, "p8", extra={".DS_Store": "x", "analyze/.DS_Store": "x"},
                        ignore=("coverage/", ".DS_Store"))
    r, d = _co(ctx, root, "--create", "uj", "--bugfix")
    if r.returncode != 0 or (root / "specs/cycle-05-x").exists():
        problems.append(f"8. .DS_Store: rc={r.returncode} {d} {_orphan_files(root)}")
    return done(ctx, problems)


def _mac_suspension_subcycle(ctx):
    """A felfüggesztés kapuja a pontos azonosítóval: a jelölő `cycle-12.1_bugfix_x`, a fő ágon a `12` lezárt,
    a `12.1` címsora nyitott → `exit 1` (`mac_susp_pending`) — a régi illesztés a `12` lezárt címsorát
    „beolvadt”-nak olvasta."""
    root = project(ctx, conventions(), files={
        "specs/roadmap.md": rm_text(rm_block(12, "A", True), sub_block("12.1", "Javítás"), rm_block(13, "Fut")),
        "specs/cycle-13-fut/suspended.md": "# Felfüggesztve\n\n**Hibajavító ciklus:** `cycle-12.1_bugfix_x`\n"})
    r = script(ctx, "main-ahead-check.py", "--suspension", "specs/cycle-13-fut", cwd=root)
    problems = []
    expect(r, 1, "cycle-12.1_bugfix_x", "még nincs lezárva", problems=problems, label="12.1 nyitott")
    return done(ctx, problems)


def _mac_suspension_later_bugfix(ctx):
    """A jelölő `12.1`-e beolvadt (✅), de egy másik ágon nyitott `cycle-12.2_bugfix_y` áll a felfüggesztett 13
    előtt → `exit 1`, az új üzenettel és a nyitott ciklus nevével; nélküle `exit 0`."""
    files = {"specs/roadmap.md": rm_text(rm_block(12, "A", True), sub_block("12.1", "Javítás", True), rm_block(13, "Fut")),
             "specs/cycle-12.1_bugfix_x/spec.md": "# Spec\n",
             "specs/cycle-13-fut/suspended.md": "# Felfüggesztve\n\n**Hibajavító ciklus:** `cycle-12.1_bugfix_x`\n"}
    root = project(ctx, conventions(), files=files)
    problems = []
    r = script(ctx, "main-ahead-check.py", "--suspension", "specs/cycle-13-fut", cwd=root)
    expect(r, 0, "lezárva", problems=problems, label="egyedül a 12.1")
    git(root, "switch", "-q", "-c", "feature/cycle-12.2_bugfix_y", "main")
    (root / "specs/cycle-12.2_bugfix_y").mkdir(parents=True)
    (root / "specs/cycle-12.2_bugfix_y/spec.md").write_text("# Spec\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-12.2: 02")
    git(root, "switch", "-q", "main")
    r = script(ctx, "main-ahead-check.py", "--suspension", "specs/cycle-13-fut", cwd=root)
    expect(r, 1, "cycle-12.2_bugfix_y", "felfüggesztett", problems=problems, label="nyitott 12.2 más ágon")
    return done(ctx, problems)


def _rmerge_subcycle_order(ctx):
    """A roadmap-szinkron a számsor szerinti helyre teszi az új ciklus-szakaszt: base `11 ✅`, `12 ✅`; ours
    `+ 13`; theirs `+ 12.1 ✅` → `11, 12, 12.1, 13`."""
    base = rm_text(rm_block(11, "A", True), rm_block(12, "B", True))
    ours = base + rm_block(13, "C")
    theirs = base + sub_block("12.1", "Javítás", True)
    d = ctx.workdir
    for name, text in (("b.md", base), ("o.md", ours), ("t.md", theirs)):
        (d / name).write_text(text, encoding="utf-8")
    r = script(ctx, "roadmap-merge.py", "--base", "b.md", "--ours", "o.md", "--theirs", "t.md", "--out", "out.md", cwd=d)
    heads = [l.split(" — ")[0] for l in (d / "out.md").read_text().splitlines() if l.startswith("## Cycle")] \
        if (d / "out.md").is_file() else []
    return done(ctx, [] if r.returncode == 0 and heads == ["## Cycle 11", "## Cycle 12", "## Cycle 12.1", "## Cycle 13"]
                else [f"rc={r.returncode} {heads} — {(r.stderr or '')[-300:]}"])


def _cis_resolve_subcycle(ctx):
    """A CI ciklus-feloldása az alsorszámmal: a `feature/cycle-12.1_bugfix_x` ág a beolvadt `cycle-12-x` mappa
    mellett a saját mappáját kapja (a PR diffjéből, az ág nevének keresztellenőrzésével), és a beolvadt PR-en
    az ág nevéből is (nem a `12`-est)."""
    problems = []
    root = project(ctx, conventions(), remote=True, files={"specs/roadmap.md": "# Roadmap\n",
                                                           "specs/cycle-12-x/spec.md": "# Spec\n"})
    git(root, "push", "-q", "origin", "main")
    git(root, "switch", "-q", "-c", "feature/cycle-12.1_bugfix_x", "main")
    (root / "specs/cycle-12.1_bugfix_x").mkdir(parents=True)
    (root / "specs/cycle-12.1_bugfix_x/spec.md").write_text("# Spec\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-12.1: 02")
    git(root, "push", "-q", "origin", "feature/cycle-12.1_bugfix_x")
    r = _cis_resolve(ctx, root, "feature/cycle-12.1_bugfix_x")
    if r.returncode != 0 or (r.stdout or "").strip() != "specs/cycle-12.1_bugfix_x":
        problems.append(f"a PR diffjéből: rc={r.returncode} `{(r.stdout or '').strip()}` — {(r.stderr or '')[-200:]}")
    git(root, "switch", "-q", "main")
    git(root, "merge", "-q", "--no-ff", "-m", "merge", "feature/cycle-12.1_bugfix_x")
    git(root, "push", "-q", "origin", "main")
    git(root, "switch", "-q", "feature/cycle-12.1_bugfix_x")
    r = _cis_resolve(ctx, root, "feature/cycle-12.1_bugfix_x")
    if r.returncode != 0 or (r.stdout or "").strip() != "specs/cycle-12.1_bugfix_x":
        problems.append(f"beolvadt PR: rc={r.returncode} `{(r.stdout or '').strip()}` — {(r.stderr or '')[-200:]}")
    return done(ctx, problems)


def _vb_bugfix_tag(ctx):
    """A `PATCH`-lépés jele a ciklus-azonosító utáni `bugfix` tag: az új (`cycle-12.1_bugfix_x`,
    `cycle-14_bugfix_quick-flow_x`) és a régi (`cycle-34_bugfix-for-32_x`, `cycle-08_quick-flow_bugfix-for-05_x`)
    név `PATCH`; egy normál quick-flow ciklus `bugfix-…` kezdetű neve (`cycle-05_quick-flow_bugfix-login`) `MINOR`."""
    code = """
from pathlib import Path
vb = load("version-bump")
for name, want in (("cycle-12.1_bugfix_x", "PATCH"), ("cycle-14_bugfix_quick-flow_x", "PATCH"),
                   ("cycle-34_bugfix-for-32_x", "PATCH"), ("cycle-08_quick-flow_bugfix-for-05_x", "PATCH"),
                   ("cycle-05_quick-flow_bugfix-login", "MINOR"), ("cycle-06-bugfix-x", "MINOR")):
    check(name, vb.step_type(Path(name))[0], want)
"""
    return done(ctx, _sub_probe(ctx, code))


def _cs_subcycle_order_and_flow(ctx):
    """`cycle-status.py`: a `cycle-12.1_bugfix_quick-flow_x` a `12` és a `13` közé sorolódik, quick-flow
    ciklusként (a `_quick-flow_` névrész az új sorrendben is); a `12` lezárt címsora nem zárja a `12.1`-et."""
    files = {"specs/roadmap.md": rm_text(rm_block(12, "A", True), sub_block("12.1", "Javítás"), rm_block(13, "B")),
             "specs/cycle-12-a/spec.md": "# Spec\n", "specs/cycle-13-b/spec.md": "# Spec\n",
             "specs/cycle-12.1_bugfix_quick-flow_x/spec-plan.md": "# Spec-terv\n"}
    root = project(ctx, conventions(), files=files)
    code = """
cs = load("cycle-status")
check("sorrend", [p.name for p in cs.get_cycles()], ["cycle-12-a", "cycle-12.1_bugfix_quick-flow_x", "cycle-13-b"])
"""
    problems = _sub_probe(ctx, code, cwd=root)
    r = script(ctx, "cycle-status.py", "specs/cycle-12.1_bugfix_quick-flow_x", cwd=root)
    text = (r.stdout or "") + (r.stderr or "")
    if r.returncode not in (0, 1) or "spec-plan" not in text:
        problems.append(f"a 12.1 quick-flow ciklusként: rc={r.returncode} — {text[-300:]}")
    return done(ctx, problems)


def _rcl_subcycle_heading(ctx):
    """`roadmap-close.py specs/cycle-12.1_bugfix_x` csak a `12.1` címsorát zárja le, a `12`-ét nem (és fordítva)."""
    root = project(ctx, conventions(), files={"specs/roadmap.md": rm_text(rm_block(12, "A"), sub_block("12.1", "Javítás")),
                                              "specs/cycle-12.1_bugfix_x/spec.md": "# Spec\n"})
    r = script(ctx, "roadmap-close.py", "specs/cycle-12.1_bugfix_x", cwd=root)
    heads = rm_heads(root)
    return done(ctx, [] if r.returncode == 0 and heads[0].endswith("— A") and heads[1].endswith("✅")
                else [f"rc={r.returncode} {heads}"])


SUB_FOLDER_PROBES = {
    "run-tests": """
rt = load("run-tests")
check("ciklus-címke", rt.cycle_tag(".", "specs/cycle-12.1_bugfix_x").split("-cycle-")[1].split("-")[0], "12.1")
""",
    "analyze-gate-check": """
from pathlib import Path
ag = load("analyze-gate-check")
check("a 05 commit-jelölője", ag._cycle_tag(Path("specs/cycle-12.1_bugfix_x")), "cycle-12.1")
""",
    "tc8-gate-check": """
tc = load("tc8-gate-check")
check("az utolsó futás", tc.LAST_RUN_RE.search(tc.fld("f_last_run") + ": cycle-12.1").group(1), "cycle-12.1")
check("a fázis-jel", tc.PHASE_TAG_RE.search("abc cycle-12.1: 06-implement").group(1), "06-implement")
""",
    "test-inventory-check": """
ti = load("test-inventory-check")
check("a behozó ciklus", ti.SOURCE_CYCLE_RE.search("cycle-12.1: 06-implement - T001").group(0), "cycle-12.1")
""",
    "pr-round": """
import subprocess
from pathlib import Path
subprocess.run(["git", "init", "-q", "-b", "main"]); open("a", "w").write("1")
env = dict(__import__("os").environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
for msg in ("cycle-12.1: 08-doc-sync", "cycle-12: 08-doc-sync"):
    open("a", "a").write("x"); subprocess.run(["git", "add", "a"]); subprocess.run(["git", "commit", "-q", "-m", msg], env=env)
pr = load("pr-round")
sha = pr._last_doc_sync(Path("specs/cycle-12.1_bugfix_x"))
subj = subprocess.run(["git", "log", "-1", "--format=%s", sha], capture_output=True, text=True).stdout.strip() if sha else None
check("a 12.1 doc-sync commitja", subj, "cycle-12.1: 08-doc-sync")
""",
    "ds22-gate-check": None,
    "cycle-status": None,
    "main-ahead-check": """
mac = load("main-ahead-check")
rm = "## Cycle 12 — A ✅\\n\\n## Cycle 12.1 — B (bugfix)\\n"
check("a 12.1 nyitott", mac.roadmap_closed(rm, "cycle-12.1_bugfix_x"), False)
check("a 12 lezárt", mac.roadmap_closed(rm, "cycle-12-a"), True)
""",
    "cycle-open": """
co = load("cycle-open")
check("a mappanév bontása", co.split_folder("cycle-12.1_bugfix_x"), ("cycle-12.1_bugfix", "x"))
check("a következő egész", co.next_number({"specs": {(12,), (12, 1)}}), 13)
""",
    "write-scope-check": """
ws = load("write-scope-check")
check("saját ciklus", [ws.own_cycle("cycle-12.1_bugfix_x", (12, 1)), ws.own_cycle("cycle-12-a", (12, 1))], [True, False])
""",
    "sonar_common": """
sys.path.insert(0, os.path.join(sys.argv[1], "..", "plugins", "command", "sonar", "hooks"))
import sonar_common as sc
check("a Sonar-kulcs ciklusa", [sc.cycle_token("specs/cycle-12.1_bugfix_x"), sc.cycle_token("specs/cycle-12-a")],
      ["cycle-12.1", "cycle-12"])
""",
    "roadmap-close": None,
    "phase-close": """
import os
from pathlib import Path
os.makedirs("specs", exist_ok=True)
open("specs/roadmap.md", "w").write("## cycle-12 — A ✅\\n\\n## cycle-12.1 — B (bugfix) ✅\\n\\n## cycle-13 — C\\n")
pc = load("phase-close")
check("a következő ciklus a 12.1 után", pc.next_roadmap_cycle("cycle-12.1_bugfix_x"), "cycle-13")
""",
    "git-preflight": """
gp = load("git-preflight")
check("saját ág", [gp.is_own("feature/cycle-12.1_bugfix_x", "cycle-12.1_bugfix_x"),
                   gp.is_own("feature/cycle-12.1_bugfix_x", "cycle-12"), gp.is_own("feature/cycle-12-a", "cycle-12.1")],
      [True, False, False])
""",
    "phase-commit": None,
}


def _sub_folder(script_name):
    def run(ctx):
        """Az alsorszámos ciklusmappa (`cycle-12.1_bugfix_x`) a scriptben `12.1`, nem `12`."""
        code = SUB_FOLDER_PROBES[script_name]
        if code is not None:
            return done(ctx, _sub_probe(ctx, code))
        problems = []
        if script_name == "ds22-gate-check":
            d = ctx.workdir / "specs" / "cycle-12.1_bugfix_x"
            d.mkdir(parents=True)
            r = script(ctx, "ds22-gate-check.py", str(d), cwd=ctx.workdir)
            expect(r, 2, "cycle-12.1_bugfix_x", problems=problems, label="ciklusmappára futtatva")
        elif script_name == "cycle-status":
            return _cs_subcycle_order_and_flow(ctx)
        elif script_name == "roadmap-close":
            return _rcl_subcycle_heading(ctx)
        elif script_name == "phase-commit":
            root, c = _pcm_repo(ctx, cyc="cycle-12.1_bugfix_x")
            (root / c / "spec.md").write_text("# Spec\n\nx\n", encoding="utf-8")
            r = _pcm(ctx, root, "--phase", "02", "--cycle", c, tools=_pcm_green_gate(ctx))
            if r.returncode != 0 or _subject(root) != "cycle-12.1: 02-spec":
                problems.append(f"a commit tárgya: rc={r.returncode} `{_subject(root)}` — {(r.stdout + r.stderr)[-300:]}")
        return done(ctx, problems)
    return run


def _co(ctx, root, *args):
    r = script(ctx, "cycle-open.py", *args, "--json", cwd=root)
    try:
        return r, json.loads(r.stdout)
    except ValueError:
        return r, {}


def _co_next_remote(ctx):
    """Két, csak a távolin foglalt szám mellett a helyes következő."""
    root = project(ctx, conventions(), remote=True, cycle="cycle-02-a",
                   files={"specs/roadmap.md": "# R\n\n## Cycle 03 — x ✅\n"})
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
                         (["slug", "--bugfix"], "specs/cycle-03_bugfix_slug"),
                         (["slug2", "--bugfix", "--flow", "quick-flow"],
                          "specs/cycle-04_bugfix_quick-flow_slug2")):
        git(root, "switch", "-q", "main")
        r, d = _co(ctx, root, "--create", *args)
        want_branch = "feature/" + folder.split("/", 1)[1]
        if r.returncode != 0 or d.get("folder") != folder or d.get("branch") != want_branch:
            problems.append(f"--create {' '.join(args)}: rc={r.returncode} {d}")
        elif git(root, "branch", "--show-current").stdout.strip() != want_branch:
            problems.append(f"--create {' '.join(args)}: nem az új ágon áll")
    # folytatás: a saját ágon állva nincs ágváltás
    r, d = _co(ctx, root, "--create", "cycle-04_bugfix_quick-flow_slug2")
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


def _co_list_open(ctx):
    """`--list-open`: egy be nem olvasztott aktív ciklus-ág `suspended: false`-szal; egy
    `suspended.md`-s ág `true`-val; egy beolvasztott (és egy squash-beolvasztott, a mappája a
    fő ágon) ciklus-ág nem; egy csak távoli ág listázva; a munkafa és az ág változatlan;
    No-VCS mappán üres lista, `exit 0`."""
    root = project(ctx, conventions(), remote=True)
    problems = []

    def cycle_branch(branch, folder, extra=None):
        git(root, "switch", "-q", "-c", branch, "main")
        (root / "specs" / folder).mkdir(parents=True, exist_ok=True)
        (root / "specs" / folder / "spec.md").write_text("# Spec\n", encoding="utf-8")
        for rel, text in (extra or {}).items():
            (root / "specs" / folder / rel).write_text(text, encoding="utf-8")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", f"{folder}: spec")
        git(root, "switch", "-q", "main")

    cycle_branch("feature/cycle-01-aktiv", "cycle-01-aktiv")
    cycle_branch("feature/cycle-02-felfuggesztett", "cycle-02-felfuggesztett", {"suspended.md": "# F\n"})
    cycle_branch("feature/cycle-03-kesz", "cycle-03-kesz")
    git(root, "merge", "-q", "--no-ff", "-m", "merge 03", "feature/cycle-03-kesz")
    cycle_branch("feature/cycle-04-squash", "cycle-04-squash")
    git(root, "merge", "-q", "--squash", "feature/cycle-04-squash")
    git(root, "commit", "-q", "-m", "squash 04")
    cycle_branch("feature/cycle-05-tavoli", "cycle-05-tavoli")
    git(root, "push", "-q", "origin", "feature/cycle-05-tavoli")
    git(root, "fetch", "-q", "origin")
    git(root, "branch", "-q", "-D", "feature/cycle-05-tavoli")
    before = git(root, "status", "--porcelain").stdout
    r, d = _co(ctx, root, "--list-open")
    got = {i["branch"]: (i["folder"], i["suspended"], i["remote_only"]) for i in d.get("open", [])}
    want = {"feature/cycle-01-aktiv": ("specs/cycle-01-aktiv", False, False),
            "feature/cycle-02-felfuggesztett": ("specs/cycle-02-felfuggesztett", True, False),
            "feature/cycle-05-tavoli": ("specs/cycle-05-tavoli", False, True)}
    if r.returncode != 0 or got != want:
        problems.append(f"--list-open: rc={r.returncode} {got} (várt: {want})")
    head = git(root, "symbolic-ref", "--short", "HEAD").stdout.strip()
    if head != "main" or git(root, "status", "--porcelain").stdout != before:
        problems.append(f"--list-open mellékhatással: HEAD={head}")
    nov = ctx.workdir / "novcs"
    nov.mkdir()
    (nov / "conventions.md").write_text(conventions(vcs=False), encoding="utf-8")
    r = script(ctx, "cycle-open.py", "--list-open", "--json", cwd=nov)
    try:
        dn = json.loads(r.stdout)
    except ValueError:
        dn = {}
    if r.returncode != 0 or dn.get("open") != [] or dn.get("vcs") != "none":
        problems.append(f"No-VCS: rc={r.returncode} {dn}")
    return done(ctx, problems)



def _co_list_open_was_suspended(ctx):
    """`--list-open` `was_suspended`: egy ciklus-ág, amelyen a `suspended.md`-t egy commit hozzáadta,
    egy másik törölte (a szinkron után) → `suspended: false`, `was_suspended: true`, és a szöveges
    sorban a jelölő; egy soha fel nem függesztett ág → `false`; egy most felfüggesztett → mindkettő
    `true`."""
    root = project(ctx, conventions())
    susp = "# Felfüggesztve\n\n**Hibajavító ciklus:** cycle-12.1_bugfix_x\n"

    psusp = "# Felfüggesztve\n\n**Előrevett ciklus:** cycle-13_priority_p\n"

    def cycle_branch(branch, folder, steps):
        git(root, "switch", "-q", "-c", branch, "main")
        d = root / "specs" / folder
        d.mkdir(parents=True, exist_ok=True)
        (d / "spec.md").write_text("# Spec\n", encoding="utf-8")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", f"{folder}: spec")
        for step in steps:
            if step in ("suspend", "psuspend"):
                (d / "suspended.md").write_text(susp if step == "suspend" else psusp, encoding="utf-8")
            else:
                (d / "suspended.md").unlink()
            git(root, "add", "-A"); git(root, "commit", "-q", "-m", f"{folder}: {step}")
        git(root, "switch", "-q", "main")

    cycle_branch("feature/cycle-13-szinkronizalt", "cycle-13-szinkronizalt", ["suspend", "resume"])
    cycle_branch("feature/cycle-14-soha", "cycle-14-soha", [])
    cycle_branch("feature/cycle-15-most", "cycle-15-most", ["suspend"])
    cycle_branch("feature/cycle-16-elorevett", "cycle-16-elorevett", ["psuspend", "resume"])
    cycle_branch("feature/cycle-17-atszamozott", "cycle-17-atszamozott", ["suspend", "resume"])
    git(root, "switch", "-q", "feature/cycle-17-atszamozott")
    git(root, "mv", "specs/cycle-17-atszamozott", "specs/cycle-18-atszamozott")
    (root / "specs/renumber-log.md").write_text(
        "| 1 | 2026-10-29 | `cycle-17_priority_p` | `17` | `cycle-17-atszamozott` → `cycle-18-atszamozott` | "
        "`feature/cycle-17-atszamozott` → `feature/cycle-18-atszamozott` |\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-18: renumber (cycle-17 → cycle-18)")
    git(root, "branch", "-m", "feature/cycle-18-atszamozott")
    git(root, "switch", "-q", "main")
    problems = []
    r, d = _co(ctx, root, "--list-open")
    got = {i["branch"]: (i["suspended"], i.get("was_suspended")) for i in d.get("open", [])}
    want = {"feature/cycle-13-szinkronizalt": (False, True), "feature/cycle-14-soha": (False, False),
            "feature/cycle-15-most": (True, True), "feature/cycle-16-elorevett": (False, False),
            "feature/cycle-18-atszamozott": (False, True)}
    if r.returncode != 0 or got != want:
        problems.append(f"--list-open: rc={r.returncode} {got} (várt: {want})")
    keys = _rs_keys()
    rt = script(ctx, "cycle-open.py", "--list-open", cwd=root)
    mark = keys.get("co_open_was_suspended", "\0")
    line13 = next((ln for ln in (rt.stdout or "").splitlines() if "cycle-13" in ln), "")
    line15 = next((ln for ln in (rt.stdout or "").splitlines() if "cycle-15" in ln), "")
    if mark not in line13 or mark in line15:
        problems.append(f"szöveges kimenet: a jelölő nem a szinkronizált ág során áll — {rt.stdout.strip()[-300:]}")
    return done(ctx, problems)

# ── phase-commit — a fázis zárása egy hívásban ───────────────────────────────

def _pcm_repo(ctx, cyc="cycle-01-x"):
    root = project(ctx, conventions(), cycle=cyc,
                   files={"specs/roadmap.md": "# Roadmap\n\n## Cycle 01 — x\n",
                          f"specs/{cyc}/spec.md": "# Spec\n", "src/app.py": "x = 1\n"},
                   branch=f"feature/{cyc}")
    return root, f"specs/{cyc}"


def _pcm(ctx, root, *args, tools=None, env=None):
    if tools is None:
        return script(ctx, "phase-commit.py", *args, cwd=root, env=env)
    full_env = {k: v for k, v in os.environ.items() if k not in CI_ENV_KEYS}
    full_env.update(GIT_ENV, **(env or {}))
    return ctx.run([sys.executable, str(tools / "phase-commit.py"), *args], cwd=root,
                   env=full_env, stdin_devnull=True, timeout=120)


def _pcm_green_gate(ctx):
    """A scriptek másolata, a validálás záró kapuja zöld csonkkal: a commit mechanikájának
    esetei a kapu nélkül mérnek (a kaput a `phase-commit/close-gate` méri)."""
    import shutil
    base = ctx.workdir / "keret-zold"
    tools = base / "scripts"
    if not tools.is_dir():
        shutil.copytree(SCRIPTS, tools, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(SCRIPTS.parent / "lang", base / "lang")
        (tools / "validate-gate-check.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
        (tools / "phase-close-links.json").write_text("{}\n", encoding="utf-8")   # a telepített alak
    return tools


def _pcm_close_gate(ctx):
    """A `07` sikeres lezárása piros záró kapuval (`validate-gate-check --stage close`) nem
    commitol: `exit 1`, a kapu parancsával; a `HEAD` nem mozdul."""
    problems = []
    root, c = _pcm_repo(ctx)
    (root / "src" / "app.py").write_text("x = 9\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _pcm(ctx, root, "--phase", "07", "--cycle", c)
    if r.returncode != 1 or "--stage close" not in (r.stdout + r.stderr) \
            or git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append(f"piros kapu: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    return done(ctx, problems)


def _cf_round(root, c, folder="validate"):
    """Egy zöld teljes kör a mostani munkafán (a kód ujjlenyomatával és a fájával), a `HEAD` commitján."""
    fp, tree = _ff_module().worktree_fingerprint(root, revs=("HEAD",))
    v = root / c / "test-report" / folder
    (v / "round-01").mkdir(parents=True, exist_ok=True)
    (v / "validation-report.md").write_text(FR_REPORT, encoding="utf-8")
    (v / "round-01" / "results.json").write_text(json.dumps({
        "commit": git(root, "rev-parse", "HEAD").stdout.strip(), "dirty": True, "code_fingerprint": fp,
        "code_tree": tree, "fingerprint_version": 2, "results": [{"kategoria": "unit", "status": "PASS"}]}),
        encoding="utf-8")


def _index_tree(root):
    return git(root, "write-tree").stdout.strip()


def _cf_untracked(ctx):
    """A `07` záró commitja: a validált kódban egy nem követett teszttermék, a commit nem vinné →
    `exit 1`, nincs commit, a fájl neve és a két teendő; az index a hívás előtti állapotában; a
    `.gitignore`-sorral és `--add .gitignore`-ral újrahívva `exit 0`, a termék nincs a commitban."""
    problems = []
    root, c = _pcm_repo(ctx)
    tools = _pcm_green_gate(ctx)
    (root / "src" / "app.py").write_text("x = 2\n", encoding="utf-8")
    (root / "config" / "x").mkdir(parents=True)
    (root / "config" / "x" / "password").write_text("1234567890123", encoding="utf-8")
    _cf_round(root, c)
    head, index = git(root, "rev-parse", "HEAD").stdout.strip(), _index_tree(root)
    r = _pcm(ctx, root, "--phase", "07", "--cycle", c, tools=tools)
    expect(r, 1, "config/x/password", "--add <fájl>", "--add .gitignore", "Újravalidálás nem kell",
           problems=problems, label="nem követett termék")
    if git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append("nem követett termék: a commit létrejött")
    if _index_tree(root) != index:
        problems.append("nem követett termék: az index nem a hívás előtti állapotában")
    (root / ".gitignore").write_text("config/x/\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "07", "--cycle", c, "--add", ".gitignore", tools=tools)
    expect(r, 0, problems=problems, label=".gitignore + --add .gitignore")
    got = _files(root)
    if ".gitignore" not in got or "src/app.py" not in got or any(f.startswith("config/x/") for f in got):
        problems.append(f".gitignore után: a commit fájljai {sorted(got)}")
    return done(ctx, problems)


def _cf_changed(ctx):
    """A zöld kör után módosított követett fájl: a `07` záró commitja `exit 1`, „új validálási kör
    kell”, a fájl nevével, commit nélkül."""
    problems = []
    root, c = _pcm_repo(ctx)
    tools = _pcm_green_gate(ctx)
    _cf_round(root, c)
    (root / "src" / "app.py").write_text("x = 3\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _pcm(ctx, root, "--phase", "07", "--cycle", c, tools=tools)
    expect(r, 1, "src/app.py", "új validálási kör kell", problems=problems, label="változott a zöld kör óta")
    if git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append("a commit létrejött")
    if "--add .gitignore" in (r.stdout + r.stderr):
        problems.append("a változott fájlra a .gitignore teendőjét adta")
    return done(ctx, problems)


def _cf_add(ctx):
    """A validált kód egy új forrásfájlja: `--add <fájl>`-lal a `07` záró commitja `exit 0`, a fájl a commitban."""
    problems = []
    root, c = _pcm_repo(ctx)
    tools = _pcm_green_gate(ctx)
    (root / "src" / "new.py").write_text("y = 1\n", encoding="utf-8")
    _cf_round(root, c)
    expect(_pcm(ctx, root, "--phase", "07", "--cycle", c, tools=tools), 1, "src/new.py",
           problems=problems, label="--add nélkül")
    expect(_pcm(ctx, root, "--phase", "07", "--cycle", c, "--add", "src/new.py", tools=tools), 0,
           problems=problems, label="--add src/new.py")
    if "src/new.py" not in _files(root):
        problems.append("a commitban nincs src/new.py")
    return done(ctx, problems)


def _cf_pr_validate(ctx):
    """`--folder pr-validate`: a PR körének utolsó zöld teljes körével vet össze (a `validate/` köre
    nélkül is); a kör utáni változásra `exit 1`, a `pr-validate/` útjával; változatlan kódon `exit 0`."""
    problems = []
    root, c = _pcm_repo(ctx)
    tools = _pcm_green_gate(ctx)
    _cf_round(root, c, folder="pr-validate")
    (root / "src" / "app.py").write_text("x = 4\n", encoding="utf-8")
    expect(_pcm(ctx, root, "--phase", "07", "--cycle", c, "--folder", "pr-validate", tools=tools), 1,
           "pr-validate/", "src/app.py", problems=problems, label="pr-validate, változott")
    (root / "src" / "app.py").write_text("x = 1\n", encoding="utf-8")
    expect(_pcm(ctx, root, "--phase", "07", "--cycle", c, "--folder", "pr-validate", tools=tools), 0,
           problems=problems, label="pr-validate, változatlan")
    return done(ctx, problems)


def _cf_prestaged(ctx):
    """A felhasználó előre stage-elt új fájlja a megállás után is stage-elt marad (az index a másolatból
    áll vissza), a ciklus mappája nem."""
    problems = []
    root, c = _pcm_repo(ctx)
    tools = _pcm_green_gate(ctx)
    (root / "src" / "staged.py").write_text("s = 1\n", encoding="utf-8")
    git(root, "add", "src/staged.py")
    (root / "out").mkdir()
    (root / "out" / "run.log").write_text("x\n", encoding="utf-8")
    _cf_round(root, c)
    expect(_pcm(ctx, root, "--phase", "07", "--cycle", c, tools=tools), 1, "out/run.log",
           problems=problems, label="előre stage-elt fájl mellett")
    staged = set(git(root, "diff", "--cached", "--name-only").stdout.split())
    if staged != {"src/staged.py"}:
        problems.append(f"a megállás után stage-elt: {sorted(staged)}")
    return done(ctx, problems)


def _fs_write(root):
    p = root / "specs" / "cycle-26-x" / "e2e" / "out.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("{}\n", encoding="utf-8")


def _fs_untracked(ctx):
    """Idegen, nem követett út a `specs/` alatt (egy teszt a `specs/cycle-26-x/` alá írt): a `07` és a
    `06` záró commitja `exit 1`, nincs commit, a mappa nevével és a teendővel; `--keep`-pel a `07`
    `exit 0` (a záró kapun át, a commit létrejön, az út nincs benne); törlés után a `06` `exit 0`; a
    `validate-gate-check.py --stage close` kimenete az idegen út mellett ugyanaz, mint nélküle."""
    problems = []
    root, c = _pcm_repo(ctx)
    tools = _pcm_green_gate(ctx)
    (root / c / "tasks.md").write_text("# Taskok\n\n- [x] T001 kész\n", encoding="utf-8")
    plain = script(ctx, "validate-gate-check.py", c, "--stage", "close", "--folder", "validate",
                   "--conventions", "conventions.md", cwd=root)
    _fs_write(root)
    gate = script(ctx, "validate-gate-check.py", c, "--stage", "close", "--folder", "validate",
                  "--conventions", "conventions.md", cwd=root)
    if (plain.returncode, plain.stdout) != (gate.returncode, gate.stdout):
        problems.append("a validate-gate-check --stage close kimenete az idegen út miatt megváltozott")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    msg = ("--message", "cycle-01: 06-implement - kész, validálásra kész")
    for phase, extra in (("07", ()), ("06", msg)):
        r = _pcm(ctx, root, "--phase", phase, "--cycle", c, *extra, tools=tools)
        expect(r, 1, "specs/cycle-26-x/", "--keep", "ideiglenes mappába", problems=problems, label=f"{phase}, idegen út")
        if git(root, "rev-parse", "HEAD").stdout.strip() != head:
            problems.append(f"{phase}, idegen út: a commit létrejött")
    r = _pcm(ctx, root, "--phase", "07", "--cycle", c, "--keep", "specs/cycle-26-x/", tools=tools)
    expect(r, 0, problems=problems, label="07, --keep")
    if git(root, "rev-parse", "HEAD").stdout.strip() == head or any(f.startswith("specs/cycle-26-x") for f in _files(root)):
        problems.append(f"07, --keep: a commit hiányzik vagy viszi az utat: {sorted(_files(root))}")
    shutil.rmtree(root / "specs" / "cycle-26-x")
    (root / c / "tasks.md").write_text("# Taskok\n\n- [x] T001 kész\n- [x] T002 kész\n", encoding="utf-8")
    expect(_pcm(ctx, root, "--phase", "06", "--cycle", c, *msg, tools=tools), 0, problems=problems,
           label="06, törlés után")
    return done(ctx, problems)


def _fs_planning_once(ctx):
    """A tervezési fázisban (`03a`) az írási határ fogja meg az idegen utat — egy megállás, nem kettő."""
    root, c = _pcm_repo(ctx)
    (root / c / "plan.md").write_text("# Terv\n", encoding="utf-8")
    _fs_write(root)
    r = _pcm(ctx, root, "--phase", "03a", "--cycle", c)
    problems = []
    expect(r, 1, "specs/cycle-26-x", problems=problems, label="03a, idegen út")
    if "nem követett út áll" in (r.stdout + r.stderr):
        problems.append("03a: az írási határ mellett az idegen út megállása is kiíródott")
    return done(ctx, problems)


def _fs_own_stage(ctx):
    """A fázis saját, új `specs/` fájlja nem idegen: a `01` új `specs/roadmap.md`-vel és a `08` új
    `specs/test-conventions.md`-vel `exit 0`."""
    problems = []
    root = project(ctx, conventions(), files={"src/app.py": "x = 1\n"}, branch="feature/cycle-01-x")
    tools = _pcm_green_gate(ctx)
    c = "specs/cycle-01-x"
    (root / "specs").mkdir(exist_ok=True)
    (root / "specs" / "roadmap.md").write_text("# Roadmap\n\n## Cycle 01 — x\n", encoding="utf-8")
    (root / c).mkdir(parents=True)
    (root / c / "cycle-design-input.md").write_text("# Bemenet\n", encoding="utf-8")
    expect(_pcm(ctx, root, "--phase", "01", "--cycle", c, tools=tools), 0, problems=problems,
           label="01, új roadmap.md")
    (root / "specs" / "test-conventions.md").write_text("# Teszt-konvenciók\n", encoding="utf-8")
    (root / "docs-generated").mkdir()
    (root / "docs-generated" / "x.md").write_text("# x\n", encoding="utf-8")
    expect(_pcm(ctx, root, "--phase", "08", "--cycle", c, "--no-close", tools=tools), 0, problems=problems,
           label="08, új test-conventions.md")
    if "specs/test-conventions.md" not in _files(root):
        problems.append("08: a commitban nincs specs/test-conventions.md")
    return done(ctx, problems)


def _subject(root):
    return git(root, "log", "-1", "--format=%s").stdout.strip()


def _files(root):
    return set(git(root, "show", "--name-only", "--format=", "HEAD").stdout.split())


def _pcm_table(ctx):
    """A fázistábla sorai: a várt utak és a várt üzenet."""
    problems = []
    root, c = _pcm_repo(ctx)
    tools = _pcm_green_gate(ctx)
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
        r = _pcm(ctx, root, "--phase", phase, "--cycle", c, *extra, tools=tools)
        got = _files(root)
        if r.returncode != 0 or _subject(root) != subject or not must <= got:
            problems.append(f"{phase}: rc={r.returncode}, tárgy `{_subject(root)}`, fájlok {sorted(got)} — "
                            f"{(r.stdout + r.stderr).strip()[-200:]}")
    # a záró üzenet farka (a phase-close kimenete) a 04 sorában
    return done(ctx, problems)


def _pcm_implement_code_left(ctx):
    """A `06` lezárása commitolatlan kódváltozás mellett (a taskok commitjai hiányoznak) nem
    commitol: `exit 1`, a fájl nevével; a kód commitja után átmegy."""
    problems = []
    root, c = _pcm_repo(ctx)
    (root / "src" / "app.py").write_text("x = 7\n", encoding="utf-8")
    (root / c / "tasks.md").write_text("# Taskok\n\n- [x] T001 kész\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    msg = ("--message", "cycle-01: 06-implement - kész, validálásra kész")
    r = _pcm(ctx, root, "--phase", "06", "--cycle", c, *msg)
    if r.returncode != 1 or "src/app.py" not in (r.stdout + r.stderr) or git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append(f"commitolatlan kód: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    git(root, "commit", "-q", "-m", "cycle-01: T001", "src/app.py")
    r = _pcm(ctx, root, "--phase", "06", "--cycle", c, *msg)
    if r.returncode != 0 or _subject(root) != msg[1]:
        problems.append(f"a kód commitja után: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    return done(ctx, problems)

def _pcm_spec_gate_stamp(ctx):
    """A `02` lezárása `Tervezésre kész` spec mellett a `Kapu` sor bélyegét kéri: a kitöltetlen
    sorral `exit 1`, a két ellenőrzés parancsával, commit nélkül; a bélyeggel átmegy."""
    problems = []
    root, c = _pcm_repo(ctx)
    probe = ("import sys; sys.path.insert(0, sys.argv[1])\nfrom lang_keys import fld, st\n"
             "print(fld('f_status') + '\\n' + st('ready_for_plan') + '\\n' + fld('f_gate'))\n")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS)], cwd=ctx.workdir, stdin_devnull=True, timeout=60)
    f_status, ready, f_gate = r.stdout.strip().splitlines()
    spec = f"# Spec\n\n**{f_status}:** `{ready}`\n\n**{f_gate}:** {{stamp}}\n"
    (root / c / "spec.md").write_text(spec.format(stamp="_nincs még lefuttatva_"), encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    if r.returncode != 1 or "--paths-only" not in (r.stdout + r.stderr) or git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append(f"bélyeg nélkül: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    (root / c / "spec.md").write_text(spec.format(stamp="analyze-gate-check --paths-only, --temp-only — PASS (2026-10-20)"),
                                      encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    if r.returncode != 0 or _subject(root) != "cycle-01: 02-spec":
        problems.append(f"a bélyeggel: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    return done(ctx, problems)

def _pcm_doc_sync_temp(ctx):
    """A `08` lezárása ciklus mellett a gyökér `temp/` doksi-szinkron munkafájljával nem
    commitol: `exit 1`, az áthelyezés céljával; a ciklus mappájába tett fájllal átmegy."""
    problems = []
    root, c = _pcm_repo(ctx)
    (root / "docs-generated").mkdir(exist_ok=True)
    (root / "docs-generated" / "x.md").write_text("# X\n", encoding="utf-8")
    (root / "temp").mkdir()
    (root / "temp" / "doc-sync-plan.md").write_text("# Terv\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _pcm(ctx, root, "--phase", "08", "--cycle", c, "--no-close")
    if r.returncode != 1 or c not in (r.stdout + r.stderr) or git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append(f"temp/: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    (root / "temp" / "doc-sync-plan.md").rename(root / c / "doc-sync-plan.md")
    r = _pcm(ctx, root, "--phase", "08", "--cycle", c, "--no-close")
    if r.returncode != 0 or _subject(root) != "cycle-01: 08-doc-sync":
        problems.append(f"a ciklus mappájában: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    return done(ctx, problems)

def _pcm_doc_sync_open(ctx):
    """A `08` lezárása kipipálatlan `doc-sync-plan.md` tétellel vagy nyitott `doc-sync-questions.md`
    kérdéssel nem commitol (`exit 1`, a fájl és a darabszám a kimenetben) — ugyanaz a feltétel,
    amelyet a `09a` belépője mér; minden tétel `[x]` és megválaszolt kérdés mellett átmegy."""
    problems = []
    root, c = _pcm_repo(ctx)
    (root / "docs-generated").mkdir(exist_ok=True)
    (root / "docs-generated" / "x.md").write_text("# X\n", encoding="utf-8")
    (root / c / "doc-sync-plan.md").write_text("# Terv\n\n- [x] a.md — új\n- [ ] b.md — új\n", encoding="utf-8")
    (root / c / "doc-sync-questions.md").write_text("# Kérdések\n\n- [ ] Q01 — út?\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _pcm(ctx, root, "--phase", "08", "--cycle", c, "--no-close")
    out = r.stdout + r.stderr
    if r.returncode != 1 or "doc-sync-plan.md: 1" not in out or "doc-sync-questions.md: 1" not in out \
            or git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append(f"nyitott tétel: rc={r.returncode} — {out.strip()[-240:]}")
    (root / c / "doc-sync-plan.md").write_text("# Terv\n\n- [x] a.md — új\n- [x] b.md — új\n", encoding="utf-8")
    (root / c / "doc-sync-questions.md").write_text("# Kérdések\n\n- [x] Q01 — út? → (b)\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "08", "--cycle", c, "--no-close")
    if r.returncode != 0 or _subject(root) != "cycle-01: 08-doc-sync":
        problems.append(f"mind kész: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    return done(ctx, problems)

def _pcm_src1_open(ctx):
    """A `06` lezárása nem commitol (`exit 1`, `SRC1` a kimenetben), ha az `implement_sources`
    ponton példány futott, de a `check-log.md` Források-alszakaszából hiányzik a sora — ugyanaz a
    mérés, amelyet a `07` belépője végez; a sorral átmegy."""
    problems = []
    root, c = _pcm_repo(ctx)
    res = root / c / "plugins/implement_sources/attempt-01/07-kb"
    res.mkdir(parents=True)
    (res / "result.json").write_text('{"contract": 1, "status": "PASS", "message": "1 page"}\n', encoding="utf-8")
    log = root / c / "test-report/implement/check-log.md"
    log.parent.mkdir(parents=True)
    log.write_text("# Check log\n\n- T001 ok\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _pcm(ctx, root, "--phase", "06", "--cycle", c, "--no-close", "--message", "cycle-01: 06-implement")
    out = r.stdout + r.stderr
    if r.returncode != 1 or "SRC1" not in out or git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append(f"hiányzó Források-sor: rc={r.returncode} — {out.strip()[-240:]}")
    log.write_text("# Check log\n\n## Források — kódolási szabályok\n\n"
                   "- 07-kb: Coding standards — https://kb.example/pages/1\n\n- T001 ok\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "06", "--cycle", c, "--no-close", "--message", "cycle-01: 06-implement")
    out = r.stdout + r.stderr
    if "SRC1" in out:
        problems.append(f"a Források-sorral is SRC1: rc={r.returncode} — {out.strip()[-240:]}")
    return done(ctx, problems)


def _pcm_src1_roadmap(ctx):
    """A `01` lezárása nem commitol (`exit 1`, `SRC1`), ha a `cycle_open_sources` ponton példány futott, de a
    roadmap ciklus-blokkjából hiányzik a Források-mező (élő Copilot-próba: a hiány csak a `02` kapujában derült
    ki, ahol a skill a roadmaphez nem nyúlhat); a mezővel átmegy."""
    problems = []
    root, c = _pcm_repo(ctx)
    res = root / c / "plugins/cycle_open_sources/attempt-01/03-knowledge-base"
    res.mkdir(parents=True)
    (res / "result.json").write_text('{"contract": 1, "status": "PASS", "message": "2 pages"}\n', encoding="utf-8")
    (root / c / "cycle-design-input.md").write_text("# Bemenet\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _pcm(ctx, root, "--phase", "01", "--cycle", c, "--no-close")
    out = r.stdout + r.stderr
    if r.returncode != 1 or "SRC1" not in out or "roadmap.md" not in out \
            or git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append(f"hiányzó Források-mező: rc={r.returncode} — {out.strip()[-240:]}")
    (root / "specs/roadmap.md").write_text(
        "# Roadmap\n\n## Cycle 01 — x\n\n**Források — a ciklus bemenete:**\n"
        "- 03-knowledge-base: Spring Boot standards — https://kb.example/pages/1\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "01", "--cycle", c, "--no-close")
    out = r.stdout + r.stderr
    if "SRC1" in out or r.returncode != 0:
        problems.append(f"a Források-mezővel is megállt: rc={r.returncode} — {out.strip()[-240:]}")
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


# ── secrets-check — a szándékosan követett tesztkulcsok kivétel-listája ─────

KEY = "-----BEGIN PRIVATE KEY-----\n" + "A" * 64 + "\n-----END PRIVATE KEY-----\n"
EXC = ".alespec-env/secret-exceptions.txt"


def _sx_exceptions(ctx):
    """A listán álló követett kulcs figyelmeztet (`exit 0`); a listán kívüli megáll a két
    úttal; a `.alespec-secrets/` alatti követett fájl a listán is megáll; a betöltő a listát
    nem olvassa `NÉV=érték` sorként."""
    root = project(ctx, conventions(), files={"config/dev.key": KEY, ".alespec-secrets/token.txt": "x\n",
                                              ".alespec-env/README.md": "x\n"})
    problems = []
    git(root, "rm", "-q", "--cached", ".alespec-secrets/token.txt")
    git(root, "commit", "-q", "-m", "untrack")
    r = script(ctx, "secrets-check.py", cwd=root)
    expect(r, 1, "config/dev.key", EXC, "chore: secret-exceptions", "git rm --cached",
           problems=problems, label="listán kívüli kulcs")
    (root / EXC).write_text("# tesztkulcsok\nconfig/dev.key # helyi teszt=tanúsítvány kulcsa\n", encoding="utf-8")
    r = script(ctx, "secrets-check.py", cwd=root)
    expect(r, 0, "config/dev.key", problems=problems, label="listán álló kulcs (figyelmeztetés)")
    git(root, "add", "-f", ".alespec-secrets/token.txt")
    git(root, "commit", "-q", "-m", "token")
    (root / EXC).write_text("config/dev.key # teszt\n.alespec-secrets/token.txt # nem hat\n", encoding="utf-8")
    r = script(ctx, "secrets-check.py", cwd=root)
    expect(r, 1, ".alespec-secrets/token.txt", problems=problems, label=".alespec-secrets/ a listán is")
    probe = ("import sys; sys.path.insert(0, sys.argv[1]); import secrets_env as s; "
             "print(s.read_folder(s.find_root() / '.alespec-env'))")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS)], cwd=root, stdin_devnull=True, timeout=60)
    if r.returncode != 0 or "tanúsítvány" in r.stdout or "teszt" in r.stdout:
        problems.append(f"a betöltő a kivétel-listát is olvasta: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


def _sx_staged(ctx):
    """A még nem commitolt, stage-elt privát kulcs (a fázis eleji munkafa-ellenőrzés commitja
    előtt): megáll, a teendő kulcsonként az eredetet kérdezi, és a stage visszavonását is adja;
    ugyanez a kulcs a kivétel-listán átmegy (`exit 0`)."""
    root = project(ctx, conventions(), files={".alespec-env/README.md": "x\n"})
    problems = []
    (root / "certs").mkdir()
    (root / "certs" / "dev.key").write_text(KEY, encoding="utf-8")
    r = script(ctx, "secrets-check.py", cwd=root)
    expect(r, 0, problems=problems, label="követetlen kulcs")
    git(root, "add", "certs/dev.key")
    r = script(ctx, "secrets-check.py", cwd=root)
    expect(r, 1, "certs/dev.key", "honnan való", "helyben generált", "git remote -v",
           "git restore --staged", "csak a keret titok-védelmét engedi át",
           problems=problems, label="stage-elt kulcs")
    (root / EXC).write_text("certs/dev.key # helyben generált: helyi teszt-tanúsítvány\n", encoding="utf-8")
    r = script(ctx, "secrets-check.py", cwd=root)
    expect(r, 0, "certs/dev.key", problems=problems, label="stage-elt kulcs a listán")
    return done(ctx, problems)


def _pcm_secret_exception(ctx):
    """A #1 útja a fázis-commitban: a `git rm --cached` utáni stage-elt törlés `OUTSIDE`
    (commit nélkül); a kulcson megálló commit után a listára szűkített `chore` commit
    (egy stage-elt törlés az indexben marad), majd a fázis-commit átmegy; a lista nem
    hozzáadó változása és más `.alespec-env/` fájl `OUTSIDE`."""
    c = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x",
                   files={"specs/roadmap.md": "# Roadmap\n\n## Cycle 01 — x\n", f"{c}/spec.md": "# Spec\n",
                          "config/dev.key": KEY, "src/old.txt": "régi\n"},
                   branch="feature/cycle-01-x")
    problems = []
    (root / c / "spec.md").write_text("# Spec\n\nmódosítva\n", encoding="utf-8")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    # a régi tanács: git rm --cached → a stage-elt törlés nem csúszhat a fázis-commitba
    git(root, "rm", "-q", "--cached", "config/dev.key")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    expect(r, 1, "config/dev.key", "OUTSIDE", problems=problems, label="git rm --cached után")
    if git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append("a stage-elt törlés commitba került")
    git(root, "reset", "-q", "--", "config/dev.key")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    expect(r, 1, EXC, problems=problems, label="követett kulcs a fázis-commitban")
    # „tesztkulcs” → egy sor a listába, a listára szűkített commit; egy stage-elt törlés marad
    (root / ".alespec-env").mkdir(exist_ok=True)
    (root / EXC).write_text("config/dev.key # helyi teszt-kulcs, A=B\n", encoding="utf-8")
    git(root, "rm", "-q", "--cached", "src/old.txt")
    git(root, "add", EXC)
    git(root, "commit", "-q", "-m", "chore: secret-exceptions — config/dev.key", "--", EXC)
    if _files(root) != {EXC}:
        problems.append(f"a szűkített commit mást is vitt: {sorted(_files(root))}")
    if "src/old.txt" not in git(root, "diff", "--cached", "--name-only").stdout:
        problems.append("a stage-elt törlés nem maradt az indexben")
    git(root, "reset", "-q", "--", "src/old.txt")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    if r.returncode != 0 or _subject(root) != "cycle-01: 02-spec":
        problems.append(f"a lista után: rc={r.returncode} tárgy `{_subject(root)}` — {(r.stdout + r.stderr).strip()[-240:]}")
    # a lista nem hozzáadó változása és más `.alespec-env/` fájl sértés
    (root / c / "spec.md").write_text("# Spec\n\nújra\n", encoding="utf-8")
    (root / EXC).write_text("config/other.key # átírva\n", encoding="utf-8")
    (root / ".alespec-env" / "sonar.env").write_text("SONAR_MODE=none\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    expect(r, 1, EXC, ".alespec-env/sonar.env", "OUTSIDE", problems=problems, label="nem hozzáadó változás")
    return done(ctx, problems)


# ── a konvenció-kérés fájlja: gitignore-olt, az írási határ nem látja ─────────

def _pcm_request_file(ctx):
    """A `.alespec-requests/conventions-NN.md` kérés-fájl mellett a tervezési fázis-commit
    átmegy (a mappa gitignore-olt); egy követett fájl (`conventions.md`) változása `OUTSIDE`."""
    c = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x",
                   files={"specs/roadmap.md": "# Roadmap\n\n## Cycle 01 — x\n", f"{c}/spec.md": "# Spec\n",
                          ".gitignore": ".alespec-requests/*\n!.alespec-requests/README.md\n",
                          ".alespec-requests/README.md": "x\n"},
                   branch="feature/cycle-01-x")
    problems = []
    (root / ".alespec-requests" / "conventions-01.md").write_text("# Kérés\n\nSonar-küszöb: 80%\n", encoding="utf-8")
    (root / c / "spec.md").write_text("# Spec\n\nx\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    if r.returncode != 0 or _subject(root) != "cycle-01: 02-spec":
        problems.append(f"kérés-fájl mellett: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    (root / c / "spec.md").write_text("# Spec\n\ny\n", encoding="utf-8")
    (root / "conventions.md").write_text(conventions() + "\nátírva\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    expect(r, 1, "conventions.md", "OUTSIDE", problems=problems, label="a conventions.md átírva")
    return done(ctx, problems)


# ── alespec-issue — az ügyféladat-szűrés (`scan --strict`, a `send` kapuja) ───

ISSUE_CONV = ("# K\n\n**Konvenciók formátuma:** 10\n\n## Ale-spec hibajelentés\n\n"
              "**Hibajelentés célja:** `{target}`\n**Projekt-kód:** PRJ-42\n{terms}"
              "**Hibajelentés parancs:** cp {{file}} ../sent-issue.md\n")
ISSUE_FULL = ("# A keret elakadt az apps/acme-bank/login modulon\n\n**Érintett ciklus:** cycle-03-login\n"
              "**Fázis:** as-implement\n\n## Mi történt\n\napps/acme-bank/login — cluster-x/dev01\n\n"
              "### ACME 3-rétegű architektúra leképezése\n")
ISSUE_PUBLIC = ("# A keret elakadt egy modulon\n\n**Érintett ciklus:** cycle-03-<app>\n**Fázis:** as-implement\n\n"
                "## Mi történt\n\napps/<app>/<modul> — <klaszter>/<környezet>\n")
TERMS = "**Ügyfél-kifejezések:** acme-bank, Cluster X, ACME\n"


def _issue_repo(ctx, target="command", terms=TERMS):
    root = project(ctx, ISSUE_CONV.format(target=target, terms=terms),
                   files={".alespec-issues/01-x.md": ISSUE_FULL, ".alespec-issues/01-x.public.md": ISSUE_PUBLIC})
    return root


def _ai_no_jira(ctx):
    """A Jira-cél megszűnt: `Hibajelentés célja: jira` → `exit 2` az ismeretlen céllal és a
    megmaradt célokkal (`alespec-repo` · `command` · `helyben`); Jira-jegy a `command` célon át
    nyitható (a `jira` gyári plugin a ciklus pontjain dolgozik, nem a keret-hibajelentésen)."""
    problems = []
    root = _issue_repo(ctx, target="jira")
    r = script(ctx, "alespec-issue.py", "send", ".alespec-issues/01-x.md", "--body", ".alespec-issues/01-x.public.md",
               "--dry-run", cwd=root)
    expect(r, 2, "jira", "alespec-repo · command", problems=problems, label="jira cél")
    if "· jira ·" in (r.stdout or "") + (r.stderr or ""):
        problems.append("a megengedett célok közt még ott a `jira`")
    return done(ctx, problems)


def _ai_scan_strict(ctx):
    """`scan --strict`: a 2.3 mintáinak szerkezete kitalált nevekkel — kötőjeles, aláhúzásos,
    szóközös, nagybetűs alak is — `exit 1`; a küldhető változat tiszta; a projekt-kód nem
    találat; `--terms` fájlból is; `--strict` nélkül tájékoztat (`exit 0`)."""
    root = _issue_repo(ctx)
    problems = []
    r = script(ctx, "alespec-issue.py", "scan", "--strict", ".alespec-issues/01-x.md", cwd=root)
    expect(r, 1, "customer-term", problems=problems, label="elemzés")
    lines = {l.split("\t")[1] for l in r.stdout.splitlines() if l.startswith("customer-term")}
    if not {"1", "8", "10"} <= lines:
        problems.append(f"nem minden sor jelzett (1, 8, 10 kell): {sorted(lines)}")
    r = script(ctx, "alespec-issue.py", "scan", "--strict", ".alespec-issues/01-x.public.md", cwd=root)
    expect(r, 0, problems=problems, label="küldhető változat")
    (root / "code.md").write_text("# [PRJ-42] cím\n\nPRJ-42\n", encoding="utf-8")
    r = script(ctx, "alespec-issue.py", "scan", "--strict", "code.md", cwd=root)
    expect(r, 0, problems=problems, label="a projekt-kód")
    (root / "terms.txt").write_text("# ideiglenes\nlogin\n", encoding="utf-8")
    r = script(ctx, "alespec-issue.py", "scan", "--strict", "--terms", "terms.txt", ".alespec-issues/01-x.public.md", cwd=root)
    expect(r, 0, problems=problems, label="--terms (a public-ban nincs `login`)")
    r = script(ctx, "alespec-issue.py", "scan", "--strict", "--terms", "terms.txt", ".alespec-issues/01-x.md", cwd=root)
    expect(r, 1, problems=problems, label="--terms")
    r = script(ctx, "alespec-issue.py", "scan", ".alespec-issues/01-x.md", cwd=root)
    expect(r, 0, problems=problems, label="--strict nélkül")
    return done(ctx, problems)


def _ai_send_gate(ctx):
    """A `send` kapuja: a küldhető változat megy ki (`command` cél: a parancs a `.public.md`-t
    látja), a `Továbbítva` sor az elemzésbe kerül; a kifejezés a küldhető változat címében vagy
    a ciklus nevében → `exit 1`, nincs küldés (`--dry-run` mellett is); a hiányzó mező →
    `exit 2` a paranccsal; `nincs — <indok>` mellett a minták maradnak; a `helyben` célnál nem kell."""
    problems = []
    root = _issue_repo(ctx)
    sent = root.parent / "sent-issue.md"
    pub = ".alespec-issues/01-x.public.md"
    (root / pub).write_text(ISSUE_PUBLIC.replace("egy modulon", "az ACME modulon"), encoding="utf-8")
    r = script(ctx, "alespec-issue.py", "send", ".alespec-issues/01-x.md", "--body", pub, "--dry-run", cwd=root)
    expect(r, 1, "customer-term", problems=problems, label="kifejezés a címben (dry-run)")
    (root / pub).write_text(ISSUE_PUBLIC.replace("cycle-03-<app>", "cycle-03-acme-bank-login"), encoding="utf-8")
    r = script(ctx, "alespec-issue.py", "send", ".alespec-issues/01-x.md", "--body", pub, cwd=root)
    expect(r, 1, "customer-term", problems=problems, label="kifejezés a ciklus nevében")
    if sent.exists():
        problems.append("a megállás ellenére küldés történt")
    (root / pub).write_text(ISSUE_PUBLIC, encoding="utf-8")
    r = script(ctx, "alespec-issue.py", "send", ".alespec-issues/01-x.md", "--body", pub, cwd=root)
    if r.returncode != 0 or not sent.is_file() or "acme" in sent.read_text(encoding="utf-8").lower():
        problems.append(f"küldhető változat: rc={r.returncode}, elküldve: {sent.is_file()} — {(r.stdout + r.stderr).strip()[-200:]}")
    if "Továbbítva" not in (root / ".alespec-issues/01-x.md").read_text(encoding="utf-8") \
            or "Továbbítva" in (root / pub).read_text(encoding="utf-8"):
        problems.append("a `Továbbítva` sor nem az elemzésbe került")
    root2 = ctx.workdir / "b"
    root2.mkdir()
    (root2 / "conventions.md").write_text(ISSUE_CONV.format(target="command", terms=""), encoding="utf-8")
    (root2 / ".alespec-issues").mkdir()
    (root2 / ".alespec-issues" / "01-x.md").write_text(ISSUE_PUBLIC, encoding="utf-8")
    r = script(ctx, "alespec-issue.py", "send", ".alespec-issues/01-x.md", "--dry-run", cwd=root2)
    expect(r, 2, "/as-project-setup issue-report", problems=problems, label="hiányzó Ügyfél-kifejezések")
    (root2 / "conventions.md").write_text(ISSUE_CONV.format(target="command", terms="**Ügyfél-kifejezések:** nincs — belső eszköz, ügyfél nélkül\n"), encoding="utf-8")
    r = script(ctx, "alespec-issue.py", "send", ".alespec-issues/01-x.md", "--dry-run", cwd=root2)
    expect(r, 0, problems=problems, label="`nincs — <indok>`")
    (root2 / "conventions.md").write_text(ISSUE_CONV.format(target="helyben", terms=""), encoding="utf-8")
    r = script(ctx, "alespec-issue.py", "send", ".alespec-issues/01-x.md", cwd=root2)
    expect(r, 0, problems=problems, label="helyben, mező nélkül")
    r = script(ctx, "alespec-issue.py", "next", "y", cwd=root)
    expect(r, 0, ".alespec-issues/02-y.md", problems=problems, label="a .public.md nem külön sorszám")
    return done(ctx, problems)


def _ai_github_labels(ctx):
    """A GitHub-út (`gh`, a csonkkal, token nélkül): üres címkekészletnél a `send` létrehozza
    a `reported`, `alespec-issue`, `project:`, `phase:`, `platform:` címkét a rögzített
    színnel, és az `issue create` mind az ötöt viszi, `--assignee` és `--milestone` nélkül;
    ha a `label create` `403`-mal bukik, a címke kimarad, a `dropped` sor kiíródik, a küldés
    `exit 0`. A `--dry-run` parancsa a `reported`-et is mutatja."""
    problems = []
    root = project(ctx, ISSUE_CONV.format(target="alespec-repo", terms=TERMS),
                   files={".alespec-issues/01-x.md": ISSUE_FULL, ".alespec-issues/01-x.public.md": ISSUE_PUBLIC},
                   remote=True)
    # a scriptek a projekt `.claude/scripts/`-éből, a platform a nyilvántartásból (`platform:` címke)
    shutil.copytree(SCRIPTS, root / ".claude" / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    (root / ".claude" / "alespec-install.json").write_text(json.dumps(
        {"schema": 2, "platform": "claude", "version": "v1.0.0", "branch": "main", "commit": "0" * 40,
         "dirty": False, "prompt_lang": "hu", "project_lang": "hu"}), encoding="utf-8")
    tools = ROOT / "tests" / "tools"
    env = dict(os.environ, **GIT_ENV, PATH=f"{tools}{os.pathsep}{os.environ.get('PATH', '')}",
               ALESPEC_ISSUE_REPO="alespec/fixture", ALESPEC_ISSUE_GITHUB_TOKEN="")
    state = Path(str(ctx.workdir / "remote.git") + ".gh-stub.json")
    pub = ".alespec-issues/01-x.public.md"

    def send(*extra, deny=False):
        e = dict(env, GH_STUB_DENY_LABEL_CREATE="1" if deny else "0")
        return ctx.run([sys.executable, str(root / ".claude" / "scripts" / "alespec-issue.py"), "send",
                        ".alespec-issues/01-x.md", "--body", pub, *extra],
                       cwd=root, env=e, stdin_devnull=True, timeout=120)

    want = {"reported": "fbca04", "alespec-issue": "5319e7", "project:PRJ-42": "0e8a16",
            "phase:as-implement": "1d76db", "platform:claude": "c5def5"}
    r = send("--dry-run")
    expect(r, 0, "--label reported", problems=problems, label="--dry-run")
    if "--assignee" in r.stdout or "--milestone" in r.stdout:
        problems.append("--dry-run: a parancsban --assignee vagy --milestone áll")
    r = send()
    expect(r, 0, "reported", problems=problems, label="üres címkekészlet")
    st = json.loads(state.read_text()) if state.is_file() else {"labels": [], "issues": []}
    got = {lb["name"]: lb["color"] for lb in st.get("labels", [])}
    if got != want:
        problems.append(f"a létrehozott címkék: {got} (várt: {want})")
    issue = (st.get("issues") or [{}])[-1]
    if sorted(issue.get("labels", [])) != sorted(want):
        problems.append(f"az issue címkéi: {issue.get('labels')}")
    if any(a in ("--assignee", "--milestone") for a in issue.get("args", [])):
        problems.append("az issue create --assignee vagy --milestone kapcsolót kapott")
    # a jog hiánya: a címke kimarad, a küldés átmegy
    state.write_text(json.dumps({"labels": [], "issues": []}), encoding="utf-8")
    (root / ".alespec-issues" / "01-x.md").write_text(ISSUE_FULL, encoding="utf-8")
    r = send(deny=True)
    expect(r, 0, "kimaradtak", problems=problems, label="label create 403")
    st = json.loads(state.read_text())
    if st.get("labels") or (st.get("issues") or [{}])[-1].get("labels"):
        problems.append(f"403 mellett címke került az issue-ra: {st}")
    if len(st.get("issues", [])) != 1:
        problems.append("403 mellett nem jött létre az issue")
    return done(ctx, problems)


# ── product-text-check — az ügyfél-azonosító nevek tilalma (PT11) ────────────

def _pt11(ctx):
    """Egy beírt régi ügyfélnév — kötőjeles, szóközös és nagybetűs alakban — `exit 1`; a
    semleges példanév átmegy. (A név a teszt forrásában sem áll olvashatóan: megfordítva.)"""
    old = "nigol-ycagel"[::-1]
    root = ctx.workdir / "repo"
    (root / "prompts").mkdir(parents=True)
    (root / "docs").mkdir()
    (root / "docs" / "x.md").write_text(f"# Példa\n\napps/{old}/src\n\n{old.replace('-', ' ').title()} gomb\n",
                                        encoding="utf-8")
    problems = []
    r = ctx.run([sys.executable, str(SCRIPTS / "product-text-check.py"), "--root", str(root), "--check"],
                stdin_devnull=True, timeout=60)
    if r.returncode != 1 or r.stdout.count("PT11") < 2:
        problems.append(f"régi név: rc={r.returncode} — {r.stdout.strip()[-240:]}")
    (root / "docs" / "x.md").write_text("# Példa\n\napps/acme-login/src\n\nAcme login gomb\n", encoding="utf-8")
    r = ctx.run([sys.executable, str(SCRIPTS / "product-text-check.py"), "--root", str(root), "--check"],
                stdin_devnull=True, timeout=60)
    if r.returncode != 0:
        problems.append(f"semleges név: rc={r.returncode} — {r.stdout.strip()[-240:]}")
    return done(ctx, problems)


# ── a kontextus-csökkentés: tömör kapu-kimenet, PT12, igény szerinti függőség ─

def _ag_terse(ctx):
    """A kapu-mód kimenete tömör (az összesítő sor, leltár és mátrix nélkül); a `--verbose`
    a teljeset adja; az `--emit-slices` kimenete a `--verbose`-tól független (változatlan)."""
    c = "specs/cycle-01-x"
    spec = "# Spec\n\n**Státusz:** Tervezésre kész\n\n## Definition of Done\n\n- [ ] DoD-01 — x\n"
    plan = "# Plan\n\n**Státusz:** Piszkozat\n\n## Cél és megközelítés\n\nx\n"
    root = project(ctx, conventions(), cycle="cycle-01-x",
                   files={f"{c}/spec.md": spec, f"{c}/plan.md": plan, f"{c}/tasks.md": "# Tasks\n",
                          "specs/roadmap.md": "# Roadmap\n"})
    problems = []
    r = script(ctx, "analyze-gate-check.py", c, cwd=root)
    out = r.stdout
    if "EREDMÉNY:" not in out or "--verbose" not in out:
        problems.append(f"tömör: nincs összesítő sor — {out.strip()[-200:]}")
    rv = script(ctx, "analyze-gate-check.py", c, "--verbose", cwd=root)
    if rv.returncode != r.returncode or "EREDMÉNY:" in rv.stdout:
        problems.append(f"--verbose: rc={rv.returncode} (tömör: {r.returncode}) — {rv.stdout.strip()[-200:]}")
    e1 = script(ctx, "analyze-gate-check.py", c, "--emit-slices", cwd=root)
    e2 = script(ctx, "analyze-gate-check.py", c, "--emit-slices", "--verbose", cwd=root)
    if e1.stdout != e2.stdout or "EREDMÉNY:" in e1.stdout:
        problems.append("az --emit-slices kimenete a --verbose-tól függ, vagy tömör lett")
    return done(ctx, problems)


def _pt12(ctx):
    """Egy 150 karakternél hosszabb skill-leírás `exit 1` (`PT12`); az ágensé nem számít."""
    import json as _json
    root = ctx.workdir / "repo"
    (root / "prompts" / "lang" / "hu").mkdir(parents=True)
    data = {"as-x": "alespec — " + "a" * 160,
            "as-y": {"description": "b" * 400, "role": "c"}}
    (root / "prompts" / "lang" / "hu" / "descriptions.json").write_text(_json.dumps(data), encoding="utf-8")
    problems = []
    r = ctx.run([sys.executable, str(SCRIPTS / "product-text-check.py"), "--root", str(root), "--check"],
                stdin_devnull=True, timeout=60)
    if r.returncode != 1 or "PT12" not in r.stdout or "as-y" in r.stdout:
        problems.append(f"PT12: rc={r.returncode} — {r.stdout.strip()[-240:]}")
    return done(ctx, problems)


def _on_demand_deps(ctx):
    """Az igény szerint betöltött blokk a skill függősége: a `quality-check-spec.md`
    változása a `02`-t hozza a hatókörbe (különben csendben szűkebb teszt futna)."""
    from . import deps
    problems = []
    item = deps.skills()["02-write-spec"]
    for rel in ("shared/quality-check-spec.md", "shared/drift.md", "shared/fix-mode-spec.md"):
        if rel not in item.shared:
            problems.append(f"a 02 függőségei közül hiányzik: {rel}")
    return done(ctx, problems)


# ── test-substance-check — a JS/TS teszt törzse a paraméterlista után ──────

PW_CASES = {
    "e2e/destructured.spec.ts": ('test("pw", async ({ page }, testInfo) => {\n  await page.goto("/");\n'
                                 '  expect(await page.title()).toBe("x");\n});\n', 0),
    "e2e/empty.spec.ts": ('test("üres", async ({ page }) => { });\n', 1),
    "e2e/function.spec.ts": ('it("fn", function ({ page }) {\n  expect(x).toEqual({ a: "}" });\n});\n', 0),
    "e2e/step.spec.ts": ('test("lépés", async ({ page }) => {\n  await test.step("nyit", async () => {'
                         ' await page.goto("/"); });\n  expect(1).toBe(1);\n});\n', 0),
}


def _tsc_playwright(ctx):
    """A destrukturált paraméter (`async ({ page }, testInfo) => { … }`) kapcsos zárójele nem
    törzs; az üres törzs üres marad; a `function (…)` alak és a beágyazott `test.step` rendben."""
    files = {path: text for path, (text, _) in PW_CASES.items()}
    root = project(ctx, conventions(), cycle="cycle-01-x", files=files)
    problems = []
    for path, (_, code) in PW_CASES.items():
        r = script(ctx, "test-substance-check.py", "specs/cycle-01-x", "--files", path, cwd=root)
        expect(r, code, problems=problems, label=path)
    return done(ctx, problems)



def _tsc_unittest_pattern(ctx):
    """TB2: a `unittest discover -s tests -p <fájl>` mintája a `-s` mappára vonatkozik — a
    szelektor a `tests/<fájl>`-ban; joker-mintánál és `-p` nélkül a mappa fájljaiban; a nem
    létező szelektor `exit 1`."""
    tasks = ("# T\n\n- [ ] T001 [CHECK] Futtasd: `python3 -m unittest discover -s tests -p test_a.py -k test_one -v`\n"
             "- [ ] T002 [CHECK] Futtasd: `python3 -m unittest discover -s tests -p 'test*.py' -k test_one`\n"
             "- [ ] T003 [CHECK] Futtasd: `python3 -m unittest discover -s tests -k test_one`\n")
    files = {"tests/test_a.py": "import unittest\nclass T(unittest.TestCase):\n    def test_one(self):\n        self.assertTrue(True)\n",
             "specs/cycle-01-x/tasks.md": tasks, "specs/cycle-01-x/plan.md": "# Terv\n"}
    root = project(ctx, conventions(), cycle="cycle-01-x", files=files)
    problems = []
    r = script(ctx, "test-substance-check.py", "specs/cycle-01-x", "--selectors-only", cwd=root)
    expect(r, 0, "TB2", problems=problems, label="létező szelektorok")
    (root / "specs/cycle-01-x/tasks.md").write_text(tasks.replace("-k test_one -v", "-k test_two -v"), encoding="utf-8")
    r = script(ctx, "test-substance-check.py", "specs/cycle-01-x", "--selectors-only", cwd=root)
    expect(r, 1, "T001", "test_two", problems=problems, label="nem létező szelektor")
    return done(ctx, problems)


def _cla_quoted_args(ctx):
    """`check-log-append.py … -- python3 -c "<kód szóközzel>"`: a több argumentumként érkező
    parancs idézve fűződik össze — a kód egyben fut (`exit 0`), a naplósor ✓."""
    root = project(ctx, conventions(), cycle="cycle-01-x")
    log = "specs/cycle-01-x/test-report/implement/check-log.md"
    r = script(ctx, "check-log-append.py", "--log", log, "--task", "T001", "--",
               "python3", "-c", "import sys; print('a b', sys.version_info[0])", cwd=root)
    problems = []
    expect(r, 0, "VERDICT: PASS", problems=problems, label="idézett -c kód")
    text = (root / log).read_text(encoding="utf-8") if (root / log).is_file() else ""
    if "| T001 |" not in text or "✓" not in text:
        problems.append(f"a naplósor nem ✓: {text.strip()[-300:]!r}")
    return done(ctx, problems)


def _ds22_cycle_dir(ctx):
    """`ds22-gate-check.py specs/cycle-01-x` → `exit 2`, a helyes hívással (`docs-generated/`);
    a `docs-generated/` mappára a kapu fut."""
    root = project(ctx, conventions(), cycle="cycle-01-x",
                   files={"specs/cycle-01-x/spec.md": "# S\n", "docs-generated/README.md": "# Docs\n\n- [a](a.md)\n",
                          "docs-generated/a.md": "# A\n"})
    problems = []
    r = script(ctx, "ds22-gate-check.py", "specs/cycle-01-x", cwd=root)
    expect(r, 2, "ds22-gate-check.py docs-generated/", problems=problems, label="ciklus-mappa")
    r = script(ctx, "ds22-gate-check.py", "docs-generated/", cwd=root)
    if r.returncode == 2:
        problems.append(f"docs-generated/: rc=2 — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


def _tic_unittest_paths(ctx):
    """A teszt-leltár kapuja (`item_paths`) a `unittest` parancs tesztfájlját feloldja: a
    `discover -s tests -p <fájl>` mintáját a `-s` mappában, a `-m unittest tests.modul.Osztály`
    alakot a `tests/modul.py`-ra; a pytest-útvonal változatlanul; a JVM-es szelektor (Maven `-Dit.test=Osztály#m`,
    Gradle `--tests csomag.Osztály.m`) az osztály forrásfájljára, a `target/` másolata nélkül."""
    root = ctx.workdir / "proj"
    (root / "tests").mkdir(parents=True)
    (root / "tests" / "test_a.py").write_text("x = 1\n", encoding="utf-8")
    probe = ("import importlib.util, json, sys\n"
             "sys.path.insert(0, sys.argv[1])\n"
             "spec = importlib.util.spec_from_file_location('tic', sys.argv[1] + '/test-inventory-check.py')\n"
             "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
             "from lang_keys import fld\n"
             "from pathlib import Path\n"
             "out = []\n"
             "for cmd in json.loads(sys.argv[3]):\n"
             "    item = {'fields': {fld('f_run_command'): cmd}, 'steps': []}\n"
             "    out.append(sorted(m.item_paths(item, Path(sys.argv[2]))[0]))\n"
             "print(json.dumps(out))\n")
    (root / "src" / "test" / "java" / "com" / "x").mkdir(parents=True)
    (root / "src" / "test" / "java" / "com" / "x" / "FooIT.java").write_text("class FooIT {}\n", encoding="utf-8")
    (root / "target" / "x").mkdir(parents=True)
    (root / "target" / "x" / "FooIT.java").write_text("// generált másolat\n", encoding="utf-8")
    cmds = ["python3 -m unittest discover -s tests -p test_a.py -k test_one",
            "python3 -m unittest -v tests.test_a.T.test_one", "pytest tests/test_a.py::test_one",
            "./mvnw -B verify -Dit.test=FooIT#bar -Dtest=NONE -Dsurefire.failIfNoSpecifiedTests=false",
            "./gradlew test --tests com.x.FooIT.bar"]
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS), str(root), json.dumps(cmds)], cwd=ctx.workdir,
                stdin_devnull=True, timeout=60)
    try:
        got = json.loads(r.stdout)
    except ValueError:
        got = None
    want = [["tests/test_a.py"]] * 3 + [["src/test/java/com/x/FooIT.java"]] * 2
    return done(ctx, [] if got == want else [f"item_paths: rc={r.returncode} {got} (várt: {want}) — "
                                              f"{(r.stderr or '').strip()[-300:]}"])

TIC_CONV = ("# Konvenciók\n\n## Teszt-futtatás\n\n**Teszt-kategóriák:** unit, manual\n\n### Tesztfájl-helyek\n\n"
            "| Kategória | Glob | Prefix |\n|---|---|---|\n| unit | `test/unit/test_*.py` | {u} |\n| manual | — | `M` |\n")
TIC_LEGACY = ("# Teszt-leltár\n\n## unit\n\n### TI-001 — Az egészség-végpont\n\n- **Környezet:** local\n- **Cél:** UP\n"
              "- **Lépések:**\n  1. `pytest test/unit/test_health.py::test_up`\n- **Elvárt eredmény:** `UP`\n"
              "- **Futtató parancs:** `python3 -m pytest test/unit/test_health.py::test_up -q`\n- **Recept:** R01\n"
              "- **Utolsó futás:** 2026-11-30 (local)\n- **Forrás-ciklus:** cycle-01\n\n"
              "### TL-002 — Régi — **Kivezetve**\n\n- **Kivezetve:** megszűnt, utódja TI-001\n- **Forrás-ciklus:** cycle-01\n")
TIC_TC = "# Teszt-konvenciók\n\n## 1. Recept-regiszter\n\n### R01 — Indítás\n\n- **Leltár-tételek:** TI-001\n"
TIC_MANUAL = ("# TI-M-0001 — Kiadás előtt a nyitólap betölt\n\n- **Környezet:** remote\n- **Cél:** a nyitólap betölt\n"
              "- **Lépések:**\n  1. a `https://app.example.local/` megnyitása → a verziószám\n"
              "- **Elvárt eredmény:** a nyitólap betölt\n- **Utolsó futás:** 2026-11-30 (remote)\n"
              "- **Forrás-ciklus:** cycle-01\n")


def _tic_layout(ctx):
    """A kategória-mappás leltár (`docs-generated/test-inventory/<kategória>/TI-<PREFIX>-NNNN.md`): a régi,
    egyfájlos leltárnál a kapu megáll az átalakítás parancsával; prefix nélkül a `--migrate` nem bont; a
    prefixszel szétbont (a `TL-`/`TI-` régi számok kategóriánként `TI-U-0001`-től, a hivatkozások — a
    tételben és a `test-conventions.md`-ben — átírva, a régi fájl törölve, az index kész), és a kapu zöld; a
    kézi (minta nélküli) kategória tétele futtató parancs nélkül is zöld; a hézag, a rossz prefix, a fájlnév-
    eltérés, a gyökérben álló fájl, az elavult index és a prefix-ütközés `FAIL` (az idegen prefixű tétel nem
    számít a kategória számozásába); a `--write-index` javítja az
    indexet; a hiányzó tesztfájlhoz a váz a kategória következő számát és fájl-útvonalát adja."""
    root = ctx.workdir / "proj-inv"
    (root / "docs-generated").mkdir(parents=True)
    (root / "specs").mkdir()
    (root / "test" / "unit").mkdir(parents=True)
    (root / "test" / "unit" / "test_health.py").write_text("def test_up():\n    pass\n", encoding="utf-8")
    (root / "conventions.md").write_text(TIC_CONV.format(u="—"), encoding="utf-8")
    (root / "docs-generated" / "test-description.md").write_text(TIC_LEGACY, encoding="utf-8")
    (root / "specs" / "test-conventions.md").write_text(TIC_TC, encoding="utf-8")
    inv = root / "docs-generated" / "test-inventory"
    problems = []
    r = script(ctx, "test-inventory-check.py", cwd=root)
    expect(r, 1, "test-description.md", "--migrate", problems=problems, label="régi leltár")
    r = script(ctx, "test-inventory-check.py", "--migrate", cwd=root)
    expect(r, 1, "`unit`", problems=problems, label="átalakítás prefix nélkül")
    (root / "conventions.md").write_text(TIC_CONV.format(u="`U`"), encoding="utf-8")
    r = script(ctx, "test-inventory-check.py", "--migrate", cwd=root)
    expect(r, 0, "TI-001 → TI-U-0001", "TL-002 → TI-U-0002", problems=problems, label="átalakítás")
    if (root / "docs-generated" / "test-description.md").exists():
        problems.append("a régi leltár megmaradt")
    t2 = (inv / "unit" / "TI-U-0002.md").read_text(encoding="utf-8") if (inv / "unit" / "TI-U-0002.md").is_file() else ""
    if "utódja TI-U-0001" not in t2:
        problems.append(f"a tétel hivatkozása nincs átírva: {t2!r}")
    if "TI-U-0001" not in (root / "specs" / "test-conventions.md").read_text(encoding="utf-8"):
        problems.append("a test-conventions.md hivatkozása nincs átírva")
    (inv / "manual").mkdir()
    (inv / "manual" / "TI-M-0001.md").write_text(TIC_MANUAL, encoding="utf-8")
    r = script(ctx, "test-inventory-check.py", cwd=root)
    expect(r, 1, "manual-inventory.md", "--write-index", problems=problems, label="új kategória index nélkül")
    r = script(ctx, "test-inventory-check.py", "--write-index", cwd=root)
    expect(r, 0, "Összesített státusz: PASS", problems=problems, label="átalakítás + kézi tétel után")
    idx = (inv / "unit" / "unit-inventory.md").read_text(encoding="utf-8")
    if "[TI-U-0001](TI-U-0001.md)" not in idx or "`test/unit/test_health.py`" not in idx or "Kivezetve" not in idx:
        problems.append(f"az index: {idx!r}")
    # hibák: hézag (TI-U-0002 törölve), rossz prefix (TI-X-0003 a unit-ban), fájlnév-eltérés, gyökér-fájl
    (inv / "unit" / "TI-U-0002.md").rename(inv / "unit" / "TI-U-0003.md")
    (inv / "unit" / "TI-X-0004.md").write_text("# TI-X-0004 — x\n\n- **Forrás-ciklus:** cycle-01\n- Kivezetve\n",
                                               encoding="utf-8")
    (inv / "stray.md").write_text("x\n", encoding="utf-8")
    (inv / "unit" / "TI-U-0005.md").write_text("# TI-U-0005 — y\n\n- **Forrás-ciklus:** cycle-01\n- Kivezetve\n",
                                               encoding="utf-8")
    r = script(ctx, "test-inventory-check.py", "--write-index", cwd=root)
    expect(r, 1, "TI-U-0003` — ", "TI-U-0004` — ", "TI-X-0004` — ", "TI-U-0003.md", "stray.md", problems=problems,
           label="hibák")
    for f in (inv / "unit" / "TI-X-0004.md", inv / "stray.md", inv / "unit" / "TI-U-0005.md"):
        f.unlink()
    (inv / "unit" / "TI-U-0003.md").rename(inv / "unit" / "TI-U-0002.md")
    # új tesztfájl → váz a kategória következő számával; prefix-ütközés
    (root / "test" / "unit" / "test_more.py").write_text("def test_b():\n    pass\n", encoding="utf-8")
    r = script(ctx, "test-inventory-check.py", "--write-index", cwd=root)
    expect(r, 1, "test/unit/test_more.py", "docs-generated/test-inventory/unit/TI-U-0003.md", problems=problems,
           label="váz")
    (root / "conventions.md").write_text(TIC_CONV.format(u="`m`"), encoding="utf-8")
    r = script(ctx, "test-inventory-check.py", "--write-index", cwd=root)
    expect(r, 1, "`unit` → `m`", problems=problems, label="rossz prefix")
    (root / "conventions.md").write_text(TIC_CONV.format(u="`M`"), encoding="utf-8")
    r = script(ctx, "test-inventory-check.py", "--write-index", cwd=root)
    expect(r, 1, "`M` — ", "(`manual`, `unit`)", problems=problems, label="prefix-ütközés")
    return done(ctx, problems)


# ── failure-counter — a `test-report/` alatti mappa nem ciklus ──────────────

def _fc_misplaced(ctx):
    """A `test-report/` alatti mappa → `exit 2`, a helyes hívással (a ciklus gyökere, a
    nem alapértelmezett kör-mappa `--folder`-rel); fájl nem jön létre."""
    c = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x",
                   files={f"{c}/test-report/validate/.keep": "", f"{c}/test-report/pr-validate/.keep": ""})
    problems = []
    args = ("--result", "FAIL", "--round-type", "teljes", "--failed-item", "X", "--timestamp", "2026-10-13 10:00")
    r = script(ctx, "failure-counter.py", f"{c}/test-report/validate", *args, cwd=root)
    expect(r, 2, f"failure-counter.py {c} --result FAIL", "nem javítási kísérlet", problems=problems, label="validate")
    r = script(ctx, "failure-counter.py", f"{c}/test-report/pr-validate", "--status", cwd=root)
    expect(r, 2, f"failure-counter.py {c} --status --folder pr-validate", problems=problems, label="pr-validate")
    made = sorted(str(x.relative_to(root)) for x in root.rglob("failure-counter.json"))
    if made:
        problems.append(f"a hibás hívás fájlt hozott létre: {made}")
    r = script(ctx, "failure-counter.py", c, *args, cwd=root)
    if r.returncode != 0 or not (root / c / "test-report" / "validate" / "failure-counter.json").is_file():
        problems.append(f"a ciklus gyökerével: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


# ── a hiányzó nem-mag szakasz = el nem döntött ───────────────────────────────

def _missing_section(ctx):
    """Jelölővel bíró, `## Architektúra` nélküli `conventions.md`: a `03a` belépője
    (`exit 1`) és a terv kapuja (`exit 2`, piszkozat terv) megáll a `/as-project-setup
    architecture` paranccsal; a jóváhagyott tervnél csak figyelmeztet. A kimondott
    `nincs előírás` szakasz átmegy; a jelölő nélküli fájlt a formátum-kapu állítja meg."""
    c = "specs/cycle-01-x"
    plan = "# Plan\n\n**Státusz:** {status}\n\n## Cél és megközelítés\n\nx\n"
    root = project(ctx, conventions(arch=""), cycle="cycle-01-x",
                   files={f"{c}/spec.md": "# Spec\n", f"{c}/plan.md": plan.format(status="Piszkozat"),
                          "specs/roadmap.md": "# Roadmap\n"})
    problems = []
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-code-plan", cwd=root)
    expect(r, 1, "Architektúra", "/as-project-setup architecture", problems=problems, label="belépő")
    r = script(ctx, "analyze-gate-check.py", c, "--plan-code-only", cwd=root)
    expect(r, 2, "/as-project-setup architecture", problems=problems, label="AT1, piszkozat terv")
    (root / c / "plan.md").write_text(plan.format(status="Teszt-tervezésre kész"), encoding="utf-8")
    r = script(ctx, "analyze-gate-check.py", c, "--plan-code-only", cwd=root)
    if r.returncode == 2 or "/as-project-setup architecture" not in (r.stdout + r.stderr):
        problems.append(f"AT1, jóváhagyott terv: rc={r.returncode} (figyelmeztetés kellett) — {(r.stdout + r.stderr).strip()[-200:]}")
    (root / "conventions.md").write_text(conventions(), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-code-plan", cwd=root)
    if "undecided" in (r.stdout + r.stderr) or "hiányzik" in (r.stdout + r.stderr):
        problems.append(f"kimondott `nincs előírás`: {(r.stdout + r.stderr).strip()[-200:]}")
    (root / "conventions.md").write_text(conventions(rest=""), encoding="utf-8")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-write-tasks", cwd=root)
    expect(r, 1, "Teszt-riportolás", "/as-project-setup test-report", problems=problems, label="hiányzó teszt-riport")
    return done(ctx, problems)


# ── a quick-flow visszatérési kapuja és a PE1 gépi őre ───────────────────────

QF = "cycle-02_quick-flow_fix"
QFC = f"specs/{QF}"


def _qf_repo(ctx, vcs=True):
    return project(ctx, conventions(vcs=vcs), vcs=vcs, cycle=QF,
                   files={"specs/roadmap.md": "# Roadmap\n", "src/app.py": "x = 1\n"},
                   branch=f"feature/{QF}" if vcs else None)


def _qf_doc(root, name, status):
    (root / QFC / name).write_text(f"# {name}\n\n**Státusz:** {status}\n\nx\n", encoding="utf-8")


def _qf_commit(ctx, root, phase, msg):
    r = _pcm(ctx, root, "--phase", phase, "--cycle", QFC, "--message", msg)
    return r


def _mac_qf(ctx, root, *extra, env=None):
    return script(ctx, "main-ahead-check.py", "--skill", "as-quick-flow", "--cycle", QFC, *extra,
                  cwd=root, env=env)


def _qf_return_gate(ctx):
    """E19 (a), (b), (e)–(g): a belépő visszatéréskor a `RESUME:` sorból folytat; az
    1–2. fázisban a ciklusmappán kívüli változásra megáll (`--keep`-pel átmegy); a 3.
    fázisban és a 3. fázisból való visszalépésnél nem; új ciklusnál nem fut."""
    problems = []
    root = _qf_repo(ctx)
    r = _mac_qf(ctx, root)                                    # (e) új ciklus
    if r.returncode != 0 or "RESUME:" in r.stdout:
        problems.append(f"(e) új ciklus: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    _qf_doc(root, "spec-plan.md", "Task írásra kész")
    r = _qf_commit(ctx, root, "quick-flow-1", "QF: spec-plan jóváhagyva")
    if r.returncode != 0:
        problems.append(f"quick-flow-1: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    _qf_doc(root, "tasks.md", "Piszkozat")
    (root / "src" / "app.py").write_text("x = 2\n", encoding="utf-8")
    r = _mac_qf(ctx, root)                                    # (a) a 2. fázisban kód
    expect(r, 1, "RESUME:", "2. fázis", "src/app.py", "--keep <fájl>", problems=problems, label="(a)")
    r = _mac_qf(ctx, root, "--keep", "src/app.py")
    expect(r, 0, "RESUME:", problems=problems, label="(a) --keep")
    (root / "src" / "app.py").write_text("x = 1\n", encoding="utf-8")
    _qf_doc(root, "tasks.md", "Implementálásra kész")
    r = _qf_commit(ctx, root, "quick-flow-2", "QF: tasks jóváhagyva")
    if r.returncode != 0:
        problems.append(f"quick-flow-2: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    (root / "src" / "app.py").write_text("x = 3\n", encoding="utf-8")
    r = _mac_qf(ctx, root)                                    # (b) 3. fázis, piszkos fa
    expect(r, 0, "RESUME:", "3. fázis", problems=problems, label="(b)")
    _qf_doc(root, "spec-plan.md", "Piszkozat")
    r = _mac_qf(ctx, root)                                    # (f) visszalépés a 3. fázisból
    expect(r, 0, "RESUME:", "3. fázisból visszalépett", problems=problems, label="(f)")
    _qf_doc(root, "spec-plan.md", "Task írásra kész")
    for status, needle in (("Validálásra kész", "/as-validate-quick-flow"), ("Kész", "lezárva")):
        _qf_doc(root, "tasks.md", status)                     # (g)
        r = _mac_qf(ctx, root)
        expect(r, 0, "RESUME:", needle, problems=problems, label=f"(g) {status}")
    r = _mac_qf(ctx, root, env={"AS_CI_RUN": "1"})            # (h) CI
    if r.returncode != 0 or "RESUME:" in r.stdout:
        problems.append(f"(h) CI: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


def _qf_return_no_vcs(ctx):
    """E19 (h): No-VCS-ben csak a `RESUME:` sor fut, megállás nincs."""
    root = _qf_repo(ctx, vcs=False)
    _qf_doc(root, "spec-plan.md", "Task írásra kész")
    _qf_doc(root, "tasks.md", "Piszkozat")
    (root / "src" / "app.py").write_text("x = 2\n", encoding="utf-8")
    problems = []
    r = _mac_qf(ctx, root)
    expect(r, 0, "RESUME:", "2. fázis", problems=problems, label="No-VCS")
    return done(ctx, problems)


def _qf_pe1(ctx):
    """E19 (c), (d), (d2): a `quick-flow-1` megáll az első jóváhagyás előtt keletkezett
    (`git add`-dal felvett) `tasks.md`-n; a 3. és a 2. fázisból való visszalépés átmegy."""
    problems = []
    root = _qf_repo(ctx)
    _qf_doc(root, "spec-plan.md", "Task írásra kész")
    _qf_doc(root, "tasks.md", "Piszkozat")
    git(root, "add", f"{QFC}/tasks.md")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _qf_commit(ctx, root, "quick-flow-1", "QF: spec-plan jóváhagyva")      # (c)
    expect(r, 1, f"{QFC}/tasks.md", problems=problems, label="(c) idő előtti tasks.md")
    if git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append("(c): commit készült")
    git(root, "rm", "-q", "--cached", f"{QFC}/tasks.md")
    (root / QFC / "tasks.md").unlink()
    r = _qf_commit(ctx, root, "quick-flow-1", "QF: spec-plan jóváhagyva")
    if r.returncode != 0:
        problems.append(f"(c) törlés után: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    _qf_doc(root, "spec-plan.md", "Piszkozat")                                 # (d2)
    _qf_doc(root, "tasks.md", "Piszkozat")
    _qf_doc(root, "spec-plan.md", "Task írásra kész")
    r = _qf_commit(ctx, root, "quick-flow-1", "QF: spec-plan újra jóváhagyva")
    if r.returncode != 0:
        problems.append(f"(d2) visszalépés a 2. fázisból: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    _qf_doc(root, "tasks.md", "Implementálásra kész")
    _qf_commit(ctx, root, "quick-flow-2", "QF: tasks jóváhagyva")
    _qf_doc(root, "spec-plan.md", "Task írásra kész")                          # (d)
    (root / QFC / "spec-plan.md").write_text((root / QFC / "spec-plan.md").read_text(encoding="utf-8") + "módosítva\n",
                                             encoding="utf-8")
    r = _qf_commit(ctx, root, "quick-flow-1", "QF: spec-plan módosítva")
    if r.returncode != 0:
        problems.append(f"(d) visszalépés a 3. fázisból: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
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


# ── az apró út (`as-small-change`) scriptjei ─────────────────────────────────

SC_TESTS = ("### Tesztfájl-helyek\n\n| Kategória | Glob |\n|---|---|\n| unit | `tests/test_*.py` |\n\n")


def _sc_repo(ctx, pr="no", extra=""):
    conv = conventions(pr=pr).replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + SC_TESTS) + extra
    return project(ctx, conv, files={"config/app.yaml": "timeout: 30\nretries: 3\n",
                                     "tests/test_app.py": "x = 1\n", "VERSION": "1.4.0\n",
                                     "src/a.py": "a = 1\n", "src/b.py": "b = 1\n"})


def _scc(ctx, root, *args):
    r = script(ctx, "small-change-check.py", "--json", *args, cwd=root)
    try:
        return r, json.loads(r.stdout)
    except ValueError:
        return r, {}


def _scc_levels(ctx):
    """A méret-őr: belefér · quick-flow (4 fájl, 31 sor, nem követett új fájl, tesztfájl) ·
    teljes ciklus (a határ háromszorosa fölött); a határ a `conventions.md`-ből is."""
    problems = []
    root = _sc_repo(ctx)
    (root / "config" / "app.yaml").write_text("timeout: 60\nretries: 3\n", encoding="utf-8")
    r, d = _scc(ctx, root)
    if r.returncode != 0 or d.get("level") != "ok" or d.get("files") != 1 or d.get("lines") != 2:
        problems.append(f"egy sor: rc={r.returncode} {d}")
    (root / "new.txt").write_text("\n".join(["x"] * 31) + "\n", encoding="utf-8")
    r, d = _scc(ctx, root)
    if r.returncode != 1 or d.get("level") != "quick-flow" or d.get("lines") != 33:
        problems.append(f"31 új (nem követett) sor: rc={r.returncode} {d}")
    (root / "new.txt").unlink()
    for name in ("a", "b"):
        (root / "src" / f"{name}.py").write_text(f"{name} = 2\n", encoding="utf-8")
    (root / "src" / "c.py").write_text("c = 1\n", encoding="utf-8")
    r, d = _scc(ctx, root)
    if r.returncode != 1 or d.get("level") != "quick-flow" or d.get("files") != 4:
        problems.append(f"négy fájl: rc={r.returncode} {d}")
    git(root, "checkout", "-q", "--", "src")
    (root / "src" / "c.py").unlink()
    (root / "tests" / "test_app.py").write_text("x = 2\n", encoding="utf-8")
    r, d = _scc(ctx, root)
    if r.returncode != 1 or d.get("level") != "quick-flow" or d.get("test_files") != ["tests/test_app.py"]:
        problems.append(f"tesztfájl: rc={r.returncode} {d}")
    git(root, "checkout", "-q", "--", "tests")
    (root / "big.txt").write_text("\n".join(["x"] * 91) + "\n", encoding="utf-8")
    r = script(ctx, "small-change-check.py", cwd=root)
    expect(r, 1, "/as-add-cycles", problems=problems, label="91 sor (teljes ciklus)")
    (root / "big.txt").unlink()
    root2 = _sc_repo(type("C", (), {"workdir": ctx.workdir / "b"})(),
                     extra="")
    conv = (root2 / "conventions.md").read_text(encoding="utf-8")
    (root2 / "conventions.md").write_text(conv.replace("- **Fő branch:** `main`\n",
                                                       "- **Fő branch:** `main`\n- **Apró út határa:** 1 fájl / 1 sor\n"),
                                          encoding="utf-8")
    git(root2, "commit", "-qam", "határ")
    (root2 / "config" / "app.yaml").write_text("timeout: 60\nretries: 3\n", encoding="utf-8")
    r = script(ctx, "small-change-check.py", "--json", cwd=root2)
    try:
        d = json.loads(r.stdout)
    except ValueError:
        d = {}
    if r.returncode != 1 or d.get("limit_files") != 1 or d.get("limit_lines") != 1:
        problems.append(f"a conventions.md határa (1/1): rc={r.returncode} {d}")
    return done(ctx, problems)


def _sc_open(ctx):
    """`cycle-open.py --flow small-change`: az ág a sablonból, mappa és szám nélkül; `<jira>`
    nélkül megáll; No-VCS-ben `exit 2`."""
    problems = []
    root = _sc_repo(ctx)
    (root / "config" / "app.yaml").write_text("timeout: 60\nretries: 3\n", encoding="utf-8")
    r, d = _co(ctx, root, "--create", "config-timeout", "--flow", "small-change")
    if r.returncode != 0 or d.get("branch") != "feature/small-change-config-timeout" or d.get("folder") is not None \
            or (root / "specs").exists() or "app.yaml" not in git(root, "status", "--short").stdout:
        problems.append(f"alap: rc={r.returncode} {d}")
    root2 = project(type("C", (), {"workdir": ctx.workdir / "j"})(),
                    conventions().replace("`feature/cycle-NN-<name>`", "`feature/<jira>-cycle-NN-<name>`"))
    r, d = _co(ctx, root2, "--create", "x", "--flow", "small-change")
    if r.returncode != 2:
        problems.append(f"<jira> nélkül: rc={r.returncode} {d}")
    r, d = _co(ctx, root2, "--create", "x", "--flow", "small-change", "--jira", "ABC-7")
    if r.returncode != 0 or d.get("branch") != "feature/ABC-7-small-change-x":
        problems.append(f"--jira: rc={r.returncode} {d}")
    root3 = project(type("C", (), {"workdir": ctx.workdir / "n"})(), conventions(vcs=False), vcs=False)
    r, d = _co(ctx, root3, "--create", "x", "--flow", "small-change")
    if r.returncode != 2:
        problems.append(f"No-VCS: rc={r.returncode} {d}")
    return done(ctx, problems)


def _sc_commit(pr):
    """`phase-commit.py --phase small-change`: PR nélkül fast-forward a fő ágra és az ág
    törlése; PR-rel az ág marad; a záró farok a beolvasztást, illetve a push parancsát adja."""
    def run(ctx):
        problems = []
        root = _sc_repo(ctx, pr=pr)
        (root / "config" / "app.yaml").write_text("timeout: 60\nretries: 3\n", encoding="utf-8")
        _co(ctx, root, "--create", "config-timeout", "--flow", "small-change")
        r = script(ctx, "phase-commit.py", "--phase", "small-change", "--message", "chore: timeout 60", cwd=root)
        branch = git(root, "branch", "--show-current").stdout.strip()
        exists = bool(git(root, "branch", "--list", "feature/small-change-config-timeout").stdout.strip())
        main_subject = git(root, "log", "-1", "--format=%s", "main").stdout.strip()
        if pr == "no":
            if r.returncode != 0 or branch != "main" or exists or main_subject != "chore: timeout 60":
                problems.append(f"PR nélkül: rc={r.returncode} ág={branch} megvan={exists} main=`{main_subject}` — "
                                f"{(r.stdout + r.stderr).strip()[-200:]}")
        else:
            expect(r, 0, "git push -u origin feature/small-change-config-timeout", problems=problems, label="PR-rel")
            if branch != "feature/small-change-config-timeout" or main_subject == "chore: timeout 60":
                problems.append(f"PR-rel: ág={branch} main=`{main_subject}`")
        return done(ctx, problems)
    return run


def _sc_not_ff(ctx):
    """Ha a fő ág közben előrement, nincs beolvasztás: `exit 1`, a munkafa az ágon."""
    root = _sc_repo(ctx)
    (root / "config" / "app.yaml").write_text("timeout: 60\nretries: 3\n", encoding="utf-8")
    _co(ctx, root, "--create", "t", "--flow", "small-change")
    git(root, "stash", "-q")
    git(root, "switch", "-q", "main")
    (root / "src" / "a.py").write_text("a = 9\n", encoding="utf-8")
    git(root, "commit", "-qam", "közben")
    git(root, "switch", "-q", "feature/small-change-t")
    git(root, "stash", "pop", "-q")
    r = script(ctx, "phase-commit.py", "--phase", "small-change", "--message", "chore: t", cwd=root)
    problems = []
    expect(r, 1, "--ff-only", problems=problems, label="nem fast-forward")
    if git(root, "branch", "--show-current").stdout.strip() != "feature/small-change-t" \
            or git(root, "log", "-1", "--format=%s", "main").stdout.strip() != "közben":
        problems.append("a megállás után nem az ágon áll, vagy a fő ág megváltozott")
    return done(ctx, problems)


def _sc_version(ctx):
    """`version-bump.py --small-change`: PATCH a fő ág `VERSION`-jéből, nyom nélkül; ciklussal
    együtt használati hiba."""
    root = _sc_repo(ctx)
    _co(ctx, root, "--create", "v", "--flow", "small-change")
    problems = []
    r = script(ctx, "version-bump.py", "--small-change", cwd=root)
    expect(r, 0, "VERSION_NEXT=1.4.1", "VERSION_STEP=PATCH", "CHANGED\tVERSION", problems=problems, label="--small-change")
    if (root / "VERSION").read_text(encoding="utf-8").strip() != "1.4.1" or list(root.rglob("version-bump.json")):
        problems.append("a VERSION nem 1.4.1, vagy nyom keletkezett")
    r = script(ctx, "version-bump.py", "specs/x", "--small-change", cwd=root)
    expect(r, 2, problems=problems, label="ciklussal együtt")
    return done(ctx, problems)


def _sc_entry(ctx):
    """A belépő: az apró út a fő ág előresietésén nem áll meg, de el nem döntött Review and
    merge szakasznál igen."""
    problems = []
    root = project(ctx, conventions())
    r = script(ctx, "main-ahead-check.py", "--skill", "as-small-change", cwd=root)
    expect(r, 0, problems=problems, label="kész konvenciók")
    root2 = project(type("C", (), {"workdir": ctx.workdir / "u"})(), conventions(pr="undecided"))
    r = script(ctx, "main-ahead-check.py", "--skill", "as-small-change", cwd=root2)
    expect(r, 1, "/as-project-setup", problems=problems, label="undecided Review and merge")
    return done(ctx, problems)


# ── dod-check — a bizonyíték-címke mindkét prompt-nyelven ────────────────────

def _dod_evidence_label(ctx):
    """A `_evidence:_` (angol promptból) és a `_bizonyíték:_` címke egyaránt bizonyíték."""
    c = "specs/cycle-01-x"
    spec = ("# Spec\n\n## Definition of done\n\n- [ ] **DoD-01** — a\n      · _evidence:_ `manual: kézi ellenőrzés`\n"
            "- [ ] **DoD-02** — b\n      · _bizonyíték:_ `manual: kézi ellenőrzés`\n")
    root = project(ctx, conventions(), files={f"{c}/spec.md": spec, f"{c}/test-report/validate/round-01/results.json": "{}"})
    r = script(ctx, "dod-check.py", c, "--round-dir", f"{c}/test-report/validate/round-01", cwd=root)
    text = (r.stdout or "") + (r.stderr or "")
    problems = []
    for dod in ("DoD-01", "DoD-02"):
        line = next((ln for ln in text.splitlines() if dod in ln), "")
        if not line or "kézi ellenőrzés" not in line:
            problems.append(f"{dod}: a bizonyíték nem olvasódott be — {line!r} / {text.strip()[-200:]}")
    return done(ctx, problems)



def _dod_text_cases(ctx):
    """Riport-eszköz nélküli projekt: a `run-tests.py` a `unittest -v`/`pytest -v` szöveges
    kimenetéből tesztenkénti sorokat ír (`cases`), és a `dod-check.py` tesztnév-bizonyítéka
    ezekből igazolható — a zöld teszt ✓, a bukott ✗ (`exit 1`)."""
    probe = ("import importlib.util, json, os, sys\n"
             "sys.path.insert(0, os.path.dirname(sys.argv[1]))\n"
             "spec = importlib.util.spec_from_file_location('rt', sys.argv[1])\n"
             "rt = importlib.util.module_from_spec(spec); spec.loader.exec_module(rt)\n"
             "print(json.dumps(rt.text_cases(sys.stdin.read())))\n")
    output = ("test_ok (tests.test_x.T.test_ok) ... ok\ntest_bad (tests.test_x.T) ... FAIL\n"
              "tests/test_y.py::test_py PASSED\n\nRan 2 tests in 0.001s\n")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS / "run-tests.py")], cwd=ctx.workdir,
                input=output, timeout=60)
    problems = []
    try:
        cases = json.loads(r.stdout)
    except ValueError:
        return done(ctx, [f"text_cases: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-300:]}"])
    want = [("test_ok", "tests.test_x.T", "PASS"), ("test_bad", "tests.test_x.T", "FAIL"),
            ("test_py", "tests/test_y.py", "PASS")]
    if [(c["name"], c["classname"], c["status"]) for c in cases] != want:
        problems.append(f"text_cases: {cases}")
    c = "specs/cycle-01-x"
    spec = ("# Spec\n\n## Definition of done\n\n- [ ] **DoD-01** — a\n      · _bizonyíték:_ `test_ok`\n"
            "- [ ] **DoD-02** — b\n      · _bizonyíték:_ `test_py`\n")
    results = json.dumps({"results": [{"kategoria": "unit", "parancs": "python3 -m unittest -v",
                                       "status": "PASS", "cases": cases}]})
    rd = f"{c}/test-report/validate/round-01"
    root = project(ctx, conventions(), files={f"{c}/spec.md": spec, f"{rd}/results.json": results})
    r = script(ctx, "dod-check.py", c, "--round-dir", rd, cwd=root)
    expect(r, 0, "DoD-01", "DoD-02", problems=problems, label="zöld tesztnév-bizonyíték")
    (root / c / "spec.md").write_text(spec.replace("`test_py`", "`test_bad`"), encoding="utf-8")
    r = script(ctx, "dod-check.py", c, "--round-dir", rd, cwd=root)
    expect(r, 1, "DoD-02", problems=problems, label="bukott teszt")
    return done(ctx, problems)


def _dod_plan_chain(ctx):
    """A viselkedés-szintű bizonyíték (`[tesztnév: …]`) a terv láncán oldódik fel: a
    `Spec-lefedettség` `DoD-01` → `TC-01`, az adatlap `test_ok` → `TC-01`, a zöld `test_ok` → ✓;
    a terven sem feloldható leírás `?`; egy le nem futott, azonosító-alakú tesztnév ✗."""
    c = "specs/cycle-01-x"
    spec = ("# Spec\n\n## Definition of done\n\n"
            "- [ ] **DoD-01** — a\n      · _bizonyíték:_ `[tesztnév: a slugify kisbetűsít]`\n"
            "- [ ] **DoD-02** — b\n      · _bizonyíték:_ `[tesztnév: a meglévő tesztek]`\n"
            "- [ ] **DoD-03** — c\n      · _bizonyíték:_ `test_missing`\n")
    plan = ("# Terv\n\n## {ts}\n\n### {cov}\n\n| Spec | Terv | Szint |\n|---|---|---|\n"
            "| spec T1 · DoD-01 | `TS-01`, `TC-01` | unit |\n| spec T2 · DoD-02 | `TS-02` | unit |\n\n"
            "### x\n\n**{tc}:** `test_ok` → `TC-01`\n")
    results = json.dumps({"results": [{"kategoria": "unit", "parancs": "python3 -m unittest -v", "status": "PASS",
                                       "cases": [{"name": "test_ok", "classname": "tests.T", "status": "PASS"}]}]})
    rd = f"{c}/test-report/validate/round-01"
    probe = ("import sys; sys.path.insert(0, sys.argv[1])\n"
             "from lang_keys import sec, fld\n"
             "print(sec('test_specification') + '\\n' + sec('spec_coverage') + '\\n' + fld('f_test_cases'))\n")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS)], cwd=ctx.workdir, stdin_devnull=True, timeout=60)
    ts, cov, tc = r.stdout.strip().splitlines()
    root = project(ctx, conventions(), files={f"{c}/spec.md": spec, f"{rd}/results.json": results,
                                              f"{c}/plan.md": plan.format(ts=ts, cov=cov, tc=tc)})
    r = script(ctx, "dod-check.py", c, "--round-dir", rd, cwd=root)
    problems = []
    rows = {}
    for ln in r.stdout.splitlines():
        if ln.startswith("| DoD-"):
            rows.setdefault(ln.split("|")[1].strip(), ln.split("|")[2].strip())
    if r.returncode != 1 or rows != {"DoD-01": "✓", "DoD-02": "?", "DoD-03": "✗"}:
        problems.append(f"rc={r.returncode} (várt 1) {rows} — {(r.stdout + r.stderr).strip()[-300:]}")
    return done(ctx, problems)

def _dod_cmd_plan_chain(ctx):
    """Egy leírás-alakú `cmd:` bizonyíték (`cmd: a build és a formátum-ellenőrzés a terv szerint`) a terv láncán
    oldódik fel: a `Spec-lefedettség` `DoD-04` → `TS-06`, a forgatókönyv lépésének parancsa
    (`./mvnw -B -ntp clean verify`) a lefutott kategória parancsával (`./mvnw -B verify`) egyenértékű → annak az
    állapota: zöld → ✓, bukott → ✗; egyenértékű lefutott parancs nélkül ✗ marad."""
    c = "specs/cycle-01-x"
    spec = ("# Spec\n\n## Definition of done\n\n- [ ] **DoD-04** — a build zöld\n"
            "      · _bizonyíték:_ `cmd: a build és a formátum-ellenőrzés a terv szerint`\n")
    probe = ("import sys; sys.path.insert(0, sys.argv[1])\n"
             "from lang_keys import sec\n"
             "print(sec('plan_test_scenarios') + '\\n' + sec('test_specification') + '\\n' + sec('spec_coverage'))\n")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS)], cwd=ctx.workdir, stdin_devnull=True, timeout=60)
    sc, ts, cov = r.stdout.strip().splitlines()
    plan = (f"# Terv\n\n## {sc}\n\n#### TS-06 [local] — a build  (DoD-04)\n\n| # | Lépés | Hívás | Elvárt |\n"
            "|---|---|---|---|\n| 1 | build | `./mvnw -B -ntp clean verify` | `0` |\n\n"
            f"## {ts}\n\n### {cov}\n\n| Spec | Terv | Szint |\n|---|---|---|\n| DoD-04 | TS-06 | build |\n")
    rd = f"{c}/test-report/validate/round-01"
    problems = []
    for cmd, status, want_rc, want in (("./mvnw -B verify", "PASS", 0, "✓"), ("./mvnw -B verify", "FAIL", 1, "✗"),
                                       ("./mvnw -B test", "PASS", 1, "✗")):
        results = json.dumps({"results": [{"kategoria": "integration", "parancs": cmd, "status": status}]})
        root = project(ctx, conventions(), files={f"{c}/spec.md": spec, f"{c}/plan.md": plan,
                                                  f"{rd}/results.json": results}, vcs=False)
        r = script(ctx, "dod-check.py", c, "--round-dir", rd, cwd=root)
        row = next((ln.split("|")[2].strip() for ln in r.stdout.splitlines() if ln.startswith("| DoD-04")), None)
        if r.returncode != want_rc or row != want:
            problems.append(f"{cmd} {status}: rc={r.returncode} (várt {want_rc}) {row} — {(r.stdout + r.stderr).strip()[-300:]}")
    return done(ctx, problems)


def _dod_ti_reuse(ctx):
    """Egy meglévő, újrahasznált teszttel (`TI-NNN`) bizonyított DoD: a `Spec-lefedettség` `DoD-01` →
    `TI-U-0001`, a leltár-tétel futtató parancsának szelektora (`::test_up`) a zöld `test_up` → ✓; a bukott
    teszt → ✗."""
    c = "specs/cycle-01-x"
    spec = "# Spec\n\n## Definition of done\n\n- [ ] **DoD-01** — a\n      · _bizonyíték:_ `[tesztnév: az egészség-végpont]`\n"
    plan = "# Terv\n\n## {ts}\n\n### {cov}\n\n| Spec | Terv | Szint |\n|---|---|---|\n| DoD-01 | `TI-U-0001` | unit |\n"
    probe = ("import sys; sys.path.insert(0, sys.argv[1])\n"
             "from lang_keys import sec\n"
             "print(sec('test_specification') + '\\n' + sec('spec_coverage'))\n")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS)], cwd=ctx.workdir, stdin_devnull=True, timeout=60)
    ts, cov = r.stdout.strip().splitlines()
    rd = f"{c}/test-report/validate/round-01"
    problems = []
    for status, want_rc, want in (("PASS", 0, "✓"), ("FAIL", 1, "✗")):
        results = json.dumps({"results": [{"kategoria": "unit", "parancs": "python3 -m pytest", "status": status,
                                           "cases": [{"name": "test_up", "classname": "test.unit.test_health",
                                                      "status": status}]}]})
        root = project(ctx, conventions(), files={f"{c}/spec.md": spec, f"{rd}/results.json": results,
                                                  f"{c}/plan.md": plan.format(ts=ts, cov=cov),
                                                  "test/unit/test_health.py": "def test_up():\n    pass\n",
                                                  "docs-generated/test-inventory/unit/TI-U-0001.md": TR_INV_U1},
                       vcs=False)
        r = script(ctx, "dod-check.py", c, "--round-dir", rd, cwd=root)
        row = next((ln.split("|")[2].strip() for ln in r.stdout.splitlines() if ln.startswith("| DoD-01")), None)
        if r.returncode != want_rc or row != want or "TI-U-0001" not in r.stdout:
            problems.append(f"{status}: rc={r.returncode} (várt {want_rc}) {row} — {(r.stdout + r.stderr).strip()[-400:]}")
    return done(ctx, problems)


# ── analyze-gate-check — a jóvá nem hagyott feltevés ────────────────────────

def _ag_open_assumption(ctx):
    """`--temp-only`: egy `- [ ] FT-NN` sorral a spec nem zárható (`FT1`, `exit 1`); a
    jóváhagyott (`- [x]`) sorral a kapu átmegy."""
    c = "specs/cycle-01-x"
    spec = ("# Spec\n\n## Ideiglenes szerkezetek\n\nnincs ideiglenes szerkezet\n\n"
            "## Feltevések (jóváhagyandó)\n\n- [{mark}] FT-01 — 30 mp időkorlát — elég a mai terheléshez\n\n"
            "## Kockázatok\n\n- nincs\n")
    root = project(ctx, conventions(), files={f"{c}/spec.md": spec.format(mark=" "),
                                              "specs/roadmap.md": "# Roadmap\n"})
    problems = []
    r = script(ctx, "analyze-gate-check.py", c, "--temp-only", cwd=root)
    expect(r, 1, "FT1", "FT-01", problems=problems, label="nyitott feltevés")
    (root / c / "spec.md").write_text(spec.format(mark="x"), encoding="utf-8")
    r = script(ctx, "analyze-gate-check.py", c, "--temp-only", cwd=root)
    expect(r, 0, problems=problems, label="jóváhagyott feltevés")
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


def _agent_gitignore(ctx):
    """Izolált telepítésnél az ágens-fájlok a `.gitignore`-ban (a telepített utak második szintje és a
    nyilvántartás), a `.github/workflows/` nem; a követett ágens-fájlokhoz a `git rm -r --cached` parancs
    sora, a git indexe érintetlen; központosított újratelepítés a blokkot kiveszi."""
    from . import layout
    from .matrix import Combo
    problems = []
    root = ctx.workdir / "gi"
    (root / ".github" / "workflows").mkdir(parents=True)
    (root / ".github" / "workflows" / "ci.yml").write_text("on: push\n", encoding="utf-8")
    git(root, "init", "-q", "-b", "main"); git(root, "add", "-A"); git(root, "commit", "-q", "-m", "init")
    res = layout.install(Combo("copilot", "hu", "hu"), root)
    if res.returncode != 0:
        return done(ctx, [f"a telepítés bukott — {(res.stdout + res.stderr)[-300:]}"])
    gi = (root / ".gitignore").read_text(encoding="utf-8")
    for rule in (".github/agents/", ".github/skills/", ".github/scripts/", ".github/alespec-blocks/",
                 ".github/alespec-install.json", ".github/copilot/settings.json"):
        if rule not in gi.splitlines():
            problems.append(f"izolált: hiányzik a `.gitignore` szabálya: {rule}")
    if "workflows" in gi:
        problems.append("izolált: a `.github/workflows/` a `.gitignore`-ba került")
    git(root, "add", "-A")
    staged = git(root, "diff", "--cached", "--name-only").stdout.split()
    leak = [f for f in staged if f.startswith(".github/") and f != ".github/workflows/ci.yml"]
    if leak:
        problems.append(f"izolált: követhető ágens-fájl maradt: {leak[:3]}")
    git(root, "commit", "-q", "-m", "telepítés")
    git(root, "add", "-f", ".github/agents"); git(root, "commit", "-q", "-m", "régi: követett ágensek")
    res = layout.install(Combo("copilot", "hu", "hu"), root)
    if "git rm -r --cached -- .github/agents" not in res.stdout:
        problems.append(f"követett ágens-fájl: nincs kiírva a parancs — {res.stdout[-400:]}")
    if not git(root, "ls-files", ".github/agents").stdout.strip():
        problems.append("követett ágens-fájl: a telepítő kivette az indexből")
    res = layout.install(Combo("copilot", "hu", "hu", ci_agent="copilot"), root,
                         extra_args=["--git-provider", "github"])
    if res.returncode != 0 or "ale-spec: agent files" in (root / ".gitignore").read_text(encoding="utf-8"):
        problems.append(f"központosított: a blokk maradt (rc={res.returncode}) — {(res.stdout + res.stderr)[-300:]}")
    return done(ctx, problems)


def _training_banner_on_write(ctx):
    """A gyakorló telepítés író skilljeiben (`00`, `01` …) a „figyelmeztetés már íráskor” blokk ott áll
    (`INCLUDE-TRAINING`), a normál telepítésben nincs nyoma (se a blokk, se a marker)."""
    from . import layout
    from .matrix import Combo
    problems = []
    for training in (False, True):
        root = ctx.workdir / f"tb-{training}"
        root.mkdir()
        git(root, "init", "-q", "-b", "main")
        res = layout.install(Combo("claude", "hu", "hu", training=training), root)
        if res.returncode != 0:
            problems.append(f"training={training}: a telepítés bukott — {(res.stdout + res.stderr)[-300:]}")
            continue
        skills = root / ".claude" / "skills"
        texts = {d.name: (d / "SKILL.md").read_text(encoding="utf-8") for d in skills.iterdir() if (d / "SKILL.md").is_file()}
        marker = [n for n, t in texts.items() if "INCLUDE-TRAINING" in t]
        block = [n for n, t in texts.items() if "training_banner.py <a fájl útja>" in t]
        if marker:
            problems.append(f"training={training}: feloldatlan marker: {marker[:3]}")
        want = {"as-01-add-cycles", "as-00-project-setup", "as-02-write-spec"}
        if training and not want <= set(block):
            problems.append(f"gyakorló: hiányzik a blokk: {sorted(want - set(block))}")
        if not training and block:
            problems.append(f"normál: a blokk bekerült: {block[:3]}")
    return done(ctx, problems)


def _sonar_podman_hidden(ctx):
    """A Sonar-pluginok (`sonar-remote`, `sonar-local`): podmannál a szkenner `--userns=keep-id`-del fut (a
    csak a tulajdonosnak olvasható `.alespec-tls/` futás-mappán a rootless konténer `AccessDeniedException`-nel
    állt meg — a Felhasználó esete), dockernél nem; a kapcsolók között a `sonar.scanner.excludeHiddenFiles`."""
    import importlib.util
    problems = []
    for name in ("sonar-remote", "sonar-local"):
        spec = importlib.util.spec_from_file_location(f"sp_{name}", ROOT / "prompts" / "plugins" / name / "run.py")
        sys.path.insert(0, str(SCRIPTS))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        got = mod.podman_keep_id('podman run --rm -v "/p:/usr/src:z" img')
        if "--userns=keep-id" not in got or mod.podman_keep_id("docker run --rm img") != "docker run --rm img":
            problems.append(f"{name}: podman_keep_id — {got}")
        if mod.podman_keep_id("podman run --userns=auto img").count("--userns") != 1:
            problems.append(f"{name}: a meglévő --userns mellé is betette")
        text = (ROOT / "prompts" / "plugins" / name / "run.py").read_text(encoding="utf-8")
        if '"sonar.scanner.excludeHiddenFiles", "true"' not in text:
            problems.append(f"{name}: nincs `sonar.scanner.excludeHiddenFiles`")
    return done(ctx, problems)


PRODUCT_SCRIPTS = ("alespec-version", "cycle-status", "local-tls", "main-ahead-check", "roadmap-close",
                   "roadmap-merge", "secrets-check", "version-bump", "worktree-setup",
                   "write-scope-check", "cycle-open", "git-preflight", "phase-commit", "small-change-check",
                   "plugin-run", "finish-pr", "setup-branch")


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


def _pcm_generated_files(ctx):
    """A szűk szabályú fázisok (`01`, `report-bug-fix`) commitja után a generált
    `cycle-status.md` sem marad commitolatlanul — a munkafa tiszta."""
    problems = []
    root, c = _pcm_repo(ctx)
    (root / c / "cycle-design-input.md").write_text("# design\n", encoding="utf-8")
    (root / "specs" / "roadmap.md").write_text("# Roadmap\n\n## Cycle 01 — x\n\nmódosítva\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "01", "--cycle", c, "--no-close")
    dirty = git(root, "status", "--porcelain").stdout.strip()
    if r.returncode != 0 or dirty:
        problems.append(f"01: rc={r.returncode}, piszkos: {dirty!r}")
    (root / c / "bugfix-01").mkdir()
    (root / c / "bugfix-01" / "bug-report.md").write_text("# Hiba\n\n**Státusz:** Rögzítve\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "report-bug-fix", "--cycle", c, "--bugfix", "01", "--no-close")
    dirty = git(root, "status", "--porcelain").stdout.strip()
    if r.returncode != 0 or dirty:
        problems.append(f"report-bug-fix: rc={r.returncode}, piszkos: {dirty!r}")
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
        has = "/as-synchronize" in (r.stdout or "")
        if r.returncode != 0 or has != want_sync:
            problems.append(f"{status}: rc={r.returncode}, szinkron-ajánlás={has} (várt {want_sync}) — "
                            f"{(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


def _phase_close_09a_sdd(ctx):
    """A `09a` farka az `SDD mode` szerint: központosított úton nincs `/as-merge`, a CI-ről szóló
    mondat és az `/as-finish-pr` kódblokk áll; izolált úton a `/clear`, az `/as-merge` kódblokk és a
    szolgáltatónál beolvasztott PR sora (`/as-finish-pr`); a hibás érték `exit 2`."""
    keys = json.loads((ROOT / "prompts/lang/status-keys.json").read_text(encoding="utf-8"))["hu"]["ui"]
    c = "specs/cycle-01-x"
    problems = []
    root = project(ctx, conventions(pr="yes"), cycle="cycle-01-x", branch="feature/cycle-01-x",
                   files={"specs/roadmap.md": "# R\n"})
    for mode in ("centralized", "isolated", "n/a"):
        (root / "conventions.md").write_text(
            conventions(pr="yes").replace("**SDD mode:** isolated", f"**SDD mode:** {mode}"),
            encoding="utf-8")
        r = script(ctx, "phase-close.py", "--phase", "09a", "--result", "pass", "--cycle", c, cwd=root)
        out = r.stdout or ""
        if mode == "centralized":
            expect(r, 0, keys["pc_09a_centralized"], f"/as-finish-pr input: @{c}", problems=problems, label=mode)
            if "/as-merge " in out:
                problems.append(f"{mode}: a farokban `/as-merge` áll — {out.strip()[-240:]}")
        elif mode == "isolated":
            expect(r, 0, keys["pc_clear"], f"/as-merge input: @{c}", f"/as-finish-pr input: @{c}",
                   problems=problems, label=mode)
        else:
            expect(r, 2, "SDD mode", problems=problems, label=mode)
    # szabály alapú zárás (L35-D14): a `.ci/`-ben csak a README áll, `CI_AGENT="none"` → a szabályok
    # mondata, az `/as-finish-pr` marad; egy belépő mellett a CI mondata
    (root / "conventions.md").write_text(
        conventions(pr="yes").replace("**SDD mode:** isolated", "**SDD mode:** centralized"), encoding="utf-8")
    (root / ".ci").mkdir(exist_ok=True)
    (root / ".ci" / "README.md").write_text('# x\n\n```\nCI_AGENT="none"\nCI_PROVIDER="github"\n```\n',
                                           encoding="utf-8")
    r = script(ctx, "phase-close.py", "--phase", "09a", "--result", "pass", "--cycle", c, cwd=root)
    expect(r, 0, keys["pc_09a_rules"], f"/as-finish-pr input: @{c}", problems=problems, label="rules")
    if keys["pc_09a_centralized"] in (r.stdout or ""):
        problems.append("rules: a CI mondata is kiíródott")
    (root / ".ci" / "ci-run-skill.sh").write_text('CI_AGENT="claude-code"\n', encoding="utf-8")
    r = script(ctx, "phase-close.py", "--phase", "09a", "--result", "pass", "--cycle", c, cwd=root)
    expect(r, 0, keys["pc_09a_centralized"], problems=problems, label="rules+belépő")
    return done(ctx, problems)


# ── a szolgáltatónál beolvasztott PR utáni lezárás (`finish-pr.py`, `/as-finish-pr`) ──────────

FP_CYCLE = "specs/cycle-01-x"


def _fp_repo(ctx, name, provider="GitHub", pr=True):
    """(gyökér, env): a ciklus ága `✅`-tel a roadmapban felküldve (ahogy az `/as-create-pr` hagyja),
    és — `pr` mellett — a PR / MR megnyitva a csonknál; a csonkok a PATH elején."""
    root = ctx.workdir / name
    root.mkdir()
    conv = conventions(pr="yes") + f"## Merge stratégia\n\n- **Szolgáltató:** {provider}\n- **Merge típusa:** squash\n\n"
    (root / "conventions.md").write_text(conv, encoding="utf-8")
    (root / FP_CYCLE).mkdir(parents=True)
    (root / FP_CYCLE / "spec.md").write_text("# Spec\n", encoding="utf-8")
    (root / "specs" / "roadmap.md").write_text("# Roadmap\n\n## Cycle 01 — x\n\n## Cycle 02 — y\n", encoding="utf-8")
    bare = ctx.workdir / f"{name}.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    git(root, "init", "-q", "-b", "main"); git(root, "add", "-A"); git(root, "commit", "-q", "-m", "init")
    git(root, "remote", "add", "origin", str(bare)); git(root, "push", "-q", "origin", "main")
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    rm = root / "specs" / "roadmap.md"
    rm.write_text(rm.read_text(encoding="utf-8").replace("## Cycle 01 — x", "## Cycle 01 — x ✅"), encoding="utf-8")
    git(root, "commit", "-q", "-am", "cycle-01: 09a-create-pr")
    git(root, "push", "-q", "-u", "origin", "feature/cycle-01-x")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GH_STUB", "GLAB_STUB"))}
    env["PATH"] = f"{ROOT / 'tests' / 'tools'}{os.pathsep}{os.environ.get('PATH', '')}"
    if pr and provider == "GitHub":
        _er_tool(root, env["PATH"], provider, "pr", "create", "--base", "main", "--head", "feature/cycle-01-x",
                 "--title", "cycle-01", "--body", "x")
    elif pr and provider == "GitLab":
        _er_tool(root, env["PATH"], provider, "mr", "create", "--source-branch", "feature/cycle-01-x",
                 "--target-branch", "main", "--title", "cycle-01", "--description", "x", "--yes")
    return root, env


def _fp_branch(root):
    return git(root, "symbolic-ref", "--short", "HEAD").stdout.strip()


def _finish_pr_github(ctx):
    """GitHub: nyitott PR → `exit 1` (a `fp_open` mondata), az ág nem vált; a szolgáltatónál
    (a csonkkal, squash) beolvasztva → `exit 0`, a fő ágon állunk, a fő ág a beolvasztott commitot
    hordozza, a roadmap `✅`-je megvan; a `phase-close --phase 09c` a következő ciklust adja."""
    keys = _rs_keys()
    problems = []
    root, env = _fp_repo(ctx, "gh")
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 1, keys["fp_open"].split("{url}")[0], problems=problems, label="nyitott PR")
    if _fp_branch(root) != "feature/cycle-01-x":
        problems.append(f"nyitott PR: ágat váltott ({_fp_branch(root)})")
    _er_tool(root, env["PATH"], "GitHub", "pr", "merge", "1", "--squash")
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 0, keys["fp_merged"].split("{url}")[0], keys["fp_roadmap_closed"], problems=problems,
           label="beolvasztott PR")
    if _fp_branch(root) != "main":
        problems.append(f"beolvasztott PR: nem a fő ágon állunk ({_fp_branch(root)})")
    if "✅" not in (root / "specs" / "roadmap.md").read_text(encoding="utf-8"):
        problems.append("beolvasztott PR: a fő ág roadmapján nincs `✅`")
    r = script(ctx, "phase-close.py", "--phase", "09c", "--result", "pass", "--cycle", FP_CYCLE, cwd=root, env=env)
    expect(r, 0, "cycle-02", problems=problems, label="phase-close 09c")
    return done(ctx, problems)


def _finish_pr_gitlab(ctx):
    """GitLab: a beolvasztott MR (`glab mr list --all -F json`, `merged`) után `exit 0`, a fő ágon."""
    keys = _rs_keys()
    problems = []
    root, env = _fp_repo(ctx, "gl", provider="GitLab")
    _er_tool(root, env["PATH"], "GitLab", "mr", "merge", "1", "--yes", "--squash")
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 0, keys["fp_merged"].split("{url}")[0], keys["fp_roadmap_closed"], problems=problems, label="GitLab")
    if _fp_branch(root) != "main":
        problems.append(f"GitLab: nem a fő ágon állunk ({_fp_branch(root)})")
    return done(ctx, problems)


def _finish_pr_reused_branch(ctx):
    """Ugyanarról az ágról két MR (a Felhasználó GitLab-esete): a `!1` beolvadt, az ág újabb commitot
    kapott → MR nélkül `exit 1` (`fp_stale`), ágváltás nélkül; a nyitott `!2` mellett `exit 1`
    (`fp_open`) — a régi, beolvasztott `!1` nem számít; a `!2` beolvasztása után `exit 0`."""
    keys = _rs_keys()
    problems = []
    root, env = _fp_repo(ctx, "reuse", provider="GitLab")
    _er_tool(root, env["PATH"], "GitLab", "mr", "merge", "1", "--yes")
    (root / FP_CYCLE / "spec.md").write_text("# Spec\n\nújabb\n", encoding="utf-8")
    git(root, "commit", "-q", "-am", "újabb commit"); git(root, "push", "-q")
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 1, keys["fp_stale"].split("(")[0], problems=problems, label="újabb commit, MR nélkül")
    if _fp_branch(root) != "feature/cycle-01-x":
        problems.append("újabb commit, MR nélkül: ágat váltott")
    _er_tool(root, env["PATH"], "GitLab", "mr", "create", "--source-branch", "feature/cycle-01-x",
             "--target-branch", "main", "--title", "cycle-01 (2)", "--description", "x", "--yes")
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 1, keys["fp_open"].split("{url}")[0], problems=problems, label="nyitott !2, beolvasztott !1 mellett")
    if _fp_branch(root) != "feature/cycle-01-x":
        problems.append("nyitott !2: ágat váltott")
    _er_tool(root, env["PATH"], "GitLab", "mr", "merge", "2", "--yes")
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 0, keys["fp_merged"].split("{url}")[0], problems=problems, label="a !2 beolvasztva")
    return done(ctx, problems)


def _finish_pr_stops(ctx):
    """A megállások: beolvasztás nélkül lezárt PR → `exit 1`; nincs PR → `exit 1`; piszkos munkafa
    egy beolvasztott PR után → `exit 1`, ágváltás nélkül; Bitbucket → `exit 3` (nem kérdezhető),
    `--merged`-del `exit 0`; a fő ág roadmapján hiányzó `✅` → `exit 0` és a figyelmeztető sor."""
    keys = _rs_keys()
    problems = []
    root, env = _fp_repo(ctx, "closed")
    _er_tool(root, env["PATH"], "GitHub", "pr", "close", "1")
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 1, keys["fp_closed"].split("{url}")[0], problems=problems, label="lezárt PR")
    root, env = _fp_repo(ctx, "nopr", pr=False)
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 1, "feature/cycle-01-x", problems=problems, label="nincs PR")
    root, env = _fp_repo(ctx, "dirty")
    _er_tool(root, env["PATH"], "GitHub", "pr", "merge", "1", "--squash")
    (root / FP_CYCLE / "spec.md").write_text("# Spec\n\nmódosítva\n", encoding="utf-8")
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 1, keys["fp_dirty"].split("{files}")[0] + "specs/cycle-01-x/spec.md", problems=problems,
           label="piszkos munkafa")
    if _fp_branch(root) != "feature/cycle-01-x":
        problems.append("piszkos munkafa: ágat váltott")
    root, env = _fp_repo(ctx, "bb", provider="Bitbucket Cloud", pr=False)
    r = script(ctx, "finish-pr.py", FP_CYCLE, cwd=root, env=env)
    expect(r, 3, "Bitbucket Cloud", problems=problems, label="Bitbucket")
    rm = root / "specs" / "roadmap.md"
    rm.write_text(rm.read_text(encoding="utf-8").replace(" ✅", ""), encoding="utf-8")
    (root / "app.txt").write_text("a ciklus kódja\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "régi PR: lezárás nélkül"); git(root, "push", "-q")
    git(root, "switch", "-q", "main"); git(root, "merge", "-q", "--squash", "feature/cycle-01-x")
    git(root, "commit", "-q", "-m", "squash"); git(root, "push", "-q", "origin", "main")
    git(root, "reset", "-q", "--hard", "HEAD~1"); git(root, "switch", "-q", "feature/cycle-01-x")
    r = script(ctx, "finish-pr.py", FP_CYCLE, "--merged", cwd=root, env=env)
    expect(r, 0, keys["fp_merged_told"].split("(")[0], keys["fp_roadmap_open"].split("`")[0], problems=problems,
           label="Bitbucket --merged, ✅ nélkül")
    if _fp_branch(root) != "main" or git(root, "log", "-1", "--format=%s").stdout.strip() != "squash":
        problems.append(f"Bitbucket --merged: a fő ág nem a beolvasztott ({_fp_branch(root)})")
    return done(ctx, problems)


def _setup_branch(ctx):
    """`setup-branch.py`: a fő ágon új ág (`feature/project-setup`, foglalt névnél `-2`), akkor is, ha már
    vannak ciklusok; egy ciklus ágán marad (`cycle`); a beállítás ágán folytat; más ágon `exit 1`."""
    problems = []
    root = project(ctx, conventions(pr="yes"), cycle="cycle-01-x")
    r = script(ctx, "setup-branch.py", cwd=root)
    expect(r, 0, "SETUP-BRANCH: feature/project-setup (new)", problems=problems, label="fő ág")
    if git(root, "symbolic-ref", "--short", "HEAD").stdout.strip() != "feature/project-setup":
        problems.append("fő ág: nem váltott a beállítás ágára")
    r = script(ctx, "setup-branch.py", cwd=root)
    expect(r, 0, "SETUP-BRANCH: feature/project-setup (continued)", problems=problems, label="folytatás")
    git(root, "switch", "-q", "main")
    r = script(ctx, "setup-branch.py", "--dry-run", cwd=root)
    expect(r, 0, "SETUP-BRANCH: feature/project-setup-2 (new)", problems=problems, label="foglalt név")
    if git(root, "symbolic-ref", "--short", "HEAD").stdout.strip() != "main":
        problems.append("--dry-run: ágat váltott")
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    r = script(ctx, "setup-branch.py", cwd=root)
    expect(r, 0, "SETUP-BRANCH: feature/cycle-01-x (cycle)", problems=problems, label="ciklus ága")
    git(root, "switch", "-q", "-c", "sajat-ag")
    r = script(ctx, "setup-branch.py", cwd=root)
    expect(r, 1, "git switch main", problems=problems, label="más ág")
    return done(ctx, problems)



def _setup_branch_install_files(ctx):
    """A friss telepítés commitolatlan keret-fájljai (`install_files.py`): a `00` git-preflightja nem
    piszkos fának veszi őket (`branch` + `install_files`), a `setup-branch.py` a beállítás ágán commitolja
    őket, a fő ág érintetlen; egy saját fájl vagy egy saját `.gitignore`-sor továbbra is `dirty`."""
    problems = []
    root = project(ctx, conventions(pr="yes"), remote=True, files={".gitignore": "target/\n"})
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "gitignore"); git(root, "push", "-q", "origin", "main")
    for rel, text in {".alespec-env/README.md": "x\n", ".alespec-hooks/sandbox.sh": "x\n", ".ci/README.md": "x\n"}.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    with open(root / ".gitignore", "a", encoding="utf-8") as f:
        f.write(".alespec-secrets/*\n!.alespec-secrets/README.md\n\n# ale-spec: agent files\n.claude/skills/\n")
    r, d = _gp(ctx, root, "--cycle", "feature/project-setup")
    if d.get("next") != "branch" or d.get("dirty") or len(d.get("install_files", [])) != 4:
        problems.append(f"csak keret-fájlok: {d}")
    r, d = _gp(ctx, root)
    if d.get("next") != "dirty":
        problems.append(f"nem a beállítás hívása — a keret-fájl is piszkos: {d}")
    (root / "sajat.txt").write_text("x\n", encoding="utf-8")
    with open(root / ".gitignore", "a", encoding="utf-8") as f:
        f.write("node_modules/\n")
    r, d = _gp(ctx, root, "--cycle", "feature/project-setup")
    if d.get("next") != "dirty" or sorted(d.get("dirty", [])) != [".gitignore", "sajat.txt"]:
        problems.append(f"saját fájl és saját .gitignore-sor: {d}")
    (root / "sajat.txt").unlink()
    lines = (root / ".gitignore").read_text(encoding="utf-8").splitlines()
    (root / ".gitignore").write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
    r = script(ctx, "setup-branch.py", cwd=root)
    expect(r, 0, "chore: ale-spec install files", problems=problems, label="a beállítás ága")
    if git(root, "status", "--porcelain").stdout.strip():
        problems.append("a keret-fájlok commitja után a fa nem tiszta")
    if git(root, "log", "-1", "--format=%s").stdout.strip() != "chore: ale-spec install files":
        problems.append("nincs `chore: ale-spec install files` commit a beállítás ágán")
    if git(root, "rev-list", "--count", "origin/main..main").stdout.strip() != "0":
        problems.append("a fő ágra is került commit")
    return done(ctx, problems)

def _phase_close_00_branch(ctx):
    """A `00` farka az ág szerint: a beállítás ágán PR-es projektben, ha az ág túl van a fő ágon,
    `/as-create-pr` (input nélkül), commit nélkül `/as-add-cycles`; PR nélkül `/as-add-cycles`; egy ciklus ágán a ciklus első nyitott fázisa (nem `/as-add-cycles`)."""
    keys = _rs_keys()
    problems = []
    root = project(ctx, conventions(pr="yes"), cycle="cycle-01-x", branch="feature/project-setup",
                   files={"specs/cycle-01-x/spec.md": "# Spec\n\n**Státusz:** Piszkozat\n"})
    r = script(ctx, "phase-close.py", "--phase", "00", "--result", "pass", cwd=root)
    expect(r, 0, "/as-add-cycles", problems=problems, label="beállítás-ág, a fő ágon túl nincs commit")
    (root / "conventions.md").write_text(conventions(pr="yes") + "\n", encoding="utf-8")
    git(root, "commit", "-q", "-am", "cycle-01: 00-project-setup")
    r = script(ctx, "phase-close.py", "--phase", "00", "--result", "pass", cwd=root)
    expect(r, 0, keys["pc_00_pr"].split("`")[0], "/as-create-pr", problems=problems, label="beállítás-ág, PR")
    if "/as-add-cycles" in (r.stdout or ""):
        problems.append("beállítás-ág, PR: `/as-add-cycles` áll")
    (root / "conventions.md").write_text(conventions(pr="no"), encoding="utf-8")
    r = script(ctx, "phase-close.py", "--phase", "00", "--result", "pass", cwd=root)
    expect(r, 0, "/as-add-cycles", problems=problems, label="beállítás-ág, PR nélkül")
    (root / "conventions.md").write_text(conventions(pr="yes") + "\n", encoding="utf-8")
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    r = script(ctx, "phase-close.py", "--phase", "00", "--result", "pass", cwd=root)
    expect(r, 0, keys["pc_00_cycle"].split("`")[0], "/as-write-spec", "cycle-01-x", problems=problems, label="ciklus ága")
    if "/as-add-cycles" in (r.stdout or "") or "/as-create-pr" in (r.stdout or ""):
        problems.append(f"ciklus ága: rossz parancs — {(r.stdout or '')[-300:]}")
    r = script(ctx, "phase-close.py", "--phase", "09a", "--result", "pass", cwd=root)
    expect(r, 0, keys["pc_09a_setup"].split("(")[0], "/as-finish-pr", problems=problems, label="09a ciklus nélkül")
    r = script(ctx, "phase-close.py", "--phase", "09c", "--result", "pass", cwd=root)
    expect(r, 0, "/as-add-cycles", problems=problems, label="09c ciklus nélkül, roadmap nélkül")
    return done(ctx, problems)


def _finish_pr_setup(ctx):
    """`finish-pr.py` ciklus nélkül, a beállítás ágán: a mostani ág PR-je; beolvasztva → `exit 0`, a fő ágon,
    roadmap-sor nélkül; a fő ágon ciklus nélkül → `exit 1`."""
    keys = _rs_keys()
    problems = []
    root, env = _fp_repo(ctx, "setup", pr=False)
    git(root, "switch", "-q", "-c", "feature/project-setup", "main")
    (root / "conventions.md").write_text((root / "conventions.md").read_text(encoding="utf-8") + "\nmódosítva\n",
                                         encoding="utf-8")
    git(root, "commit", "-q", "-am", "setup"); git(root, "push", "-q", "-u", "origin", "feature/project-setup")
    _er_tool(root, env["PATH"], "GitHub", "pr", "create", "--base", "main", "--head", "feature/project-setup",
             "--title", "project setup", "--body", "x")
    _er_tool(root, env["PATH"], "GitHub", "pr", "merge", "1", "--squash")
    # a belépő-kapu: a beolvasztás után a fő ág épp ezért jár előrébb — az `as-finish-pr` kivétel
    r = script(ctx, "main-ahead-check.py", "--skill", "as-finish-pr", cwd=root, env=env)
    expect(r, 0, problems=problems, label="belépő-kapu a beolvasztás után")
    r = script(ctx, "finish-pr.py", cwd=root, env=env)
    expect(r, 0, keys["fp_merged"].split("{url}")[0], problems=problems, label="beállítás PR")
    if "roadmap" in (r.stdout or "").lower():
        problems.append("beállítás PR: roadmap-sor áll")
    if git(root, "symbolic-ref", "--short", "HEAD").stdout.strip() != "main":
        problems.append("beállítás PR: nem a fő ágon állunk")
    r = script(ctx, "finish-pr.py", cwd=root, env=env)
    expect(r, 1, keys["fp_no_setup_branch"].split("`")[0], problems=problems, label="fő ágon, ciklus nélkül")
    return done(ctx, problems)


# ── a hibajavító ciklus vége: a felfüggesztett ciklus folytatása ─────────────

RS_BUG = "specs/cycle-12.1_bugfix_login"
RS_SUSP = "specs/cycle-13-x"
RS_ROADMAP = ("# Roadmap\n\n## Cycle 12 — a ✅\n\n## Cycle 12.1 — login (bugfix)\n\n## Cycle 13 — x\n\n"
              "## Cycle 14 — y\n")


def _rs_keys():
    return json.loads((ROOT / "prompts/lang/status-keys.json").read_text(encoding="utf-8"))["hu"]["ui"]


def _rs_repo(ctx, field="cycle-13-x · `feature/cycle-13-x` ág · 06-implement", merged=True, pr="no",
             validated=False, other_bugfix=False, sdd="isolated"):
    """Egy gites projekt: a felfüggesztett 13-as a saját ágán (`06`-nál állt, van `analyze-report.md`,
    `suspended.md`), a `12.1` hibajavító ciklus a `Felfüggesztett ciklus` mezővel; `merged` → a
    `12.1` beolvasztva a `main`-be (ott állunk), különben a `12.1` ágán állunk, beolvasztás nélkül."""
    conv = conventions(pr=pr).replace("**SDD mode:** isolated", f"**SDD mode:** {sdd}")
    root = project(ctx, conv, files={"specs/roadmap.md": RS_ROADMAP})
    git(root, "switch", "-q", "-c", "feature/cycle-13-x")
    s = root / RS_SUSP
    s.mkdir(parents=True)
    (s / "spec.md").write_text("# Spec\n\n**Státusz:** Kész\n", encoding="utf-8")
    (s / "plan.md").write_text("# Terv\n\n**Státusz:** Task írásra kész\n", encoding="utf-8")
    (s / "tasks.md").write_text("# Taskok\n\n**Státusz:** Implementálásra kész\n", encoding="utf-8")
    (s / "analyze").mkdir()
    (s / "analyze" / "analyze-report.md").write_text("# Analízis\n\n**Státusz:** PASS\n", encoding="utf-8")
    if validated:
        (s / "test-report" / "validate").mkdir(parents=True)
        (s / "test-report" / "validate" / "validation-report.md").write_text(FR_REPORT, encoding="utf-8")
    (s / "suspended.md").write_text("# Felfüggesztve\n\ncycle-12.1_bugfix_login\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: suspended (report-bug)")
    if other_bugfix:
        git(root, "switch", "-q", "main"); git(root, "switch", "-q", "-c", "feature/cycle-12.2_bugfix_y")
        o = root / "specs/cycle-12.2_bugfix_y/bugfix-01"
        o.mkdir(parents=True)
        (o / "bug-report.md").write_text("# Hibajegy 01 — y\n\n**Státusz:** Rögzítve\n**Felfüggesztett ciklus:** —\n",
                                         encoding="utf-8")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-12.2: report-bug-new")
    git(root, "switch", "-q", "main"); git(root, "switch", "-q", "-c", "feature/cycle-12.1_bugfix_login")
    b = root / RS_BUG / "bugfix-01"
    b.mkdir(parents=True)
    (b / "bug-report.md").write_text(f"# Hibajegy 01 — login\n\n**Státusz:** Bedolgozva\n"
                                     f"**Felfüggesztett ciklus:** {field}\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-12.1: 09 - done")
    if merged:
        git(root, "switch", "-q", "main")
        git(root, "merge", "-q", "--no-ff", "-m", "Merge 12.1", "feature/cycle-12.1_bugfix_login")
    return root


def _rs_check(r, problems, label, *, question=True, susp="cycle-13-x", expected="/as-analyze"):
    keys = _rs_keys()
    out = r.stdout or ""
    expect(r, 0, f"/as-synchronize input: @specs/{susp}", problems=problems, label=label)
    if "/as-write-spec" in out:
        problems.append(f"{label}: a farok újraspecifikálást ad — {out.strip()[-240:]}")
    if expected and f"`{expected} input: @specs/{susp}`" not in out:
        problems.append(f"{label}: a várható lépés nem `{expected}` — {out.strip()[-240:]}")
    if "alespec-resume-" in out:
        problems.append(f"{label}: ideiglenes útvonal a kimenetben")
    last = out.strip().splitlines()[-1] if out.strip() else ""
    q = keys["pc_resume_question"].split("`")[0]
    if question and not last.startswith(q):
        problems.append(f"{label}: az utolsó sor nem a visszaváltás kérdése: {last!r}")
    if not question and q in out:
        problems.append(f"{label}: kérdés-sor áll, pedig nem kellene — {last!r}")


def _pcl_resume_09(ctx):
    """`09` egy hibajavító ciklus végén: a felfüggesztett 13-as szinkronja (nem a `/as-write-spec`),
    a várható `/as-analyze`, a fázis, az ág, és az utolsó sor a visszaváltás kérdése."""
    problems = []
    root = _rs_repo(ctx)
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    _rs_check(r, problems, "09")
    expect(r, 0, "feature/cycle-13-x", _rs_keys()["ph_implement"].split(" (")[0], problems=problems, label="09 fázis")
    return done(ctx, problems)


def _pcl_resume_validated(ctx):
    """A felfüggesztett ciklus `validate/` zöld teljes körrel: a várható lépés `/as-validate`."""
    problems = []
    root = _rs_repo(ctx, validated=True)
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    _rs_check(r, problems, "validált", expected="/as-validate")
    return done(ctx, problems)


def _pcl_resume_09b(ctx):
    """`09b`: a `12.1` ága a helyi fő ágba nincs beolvasztva (a szolgáltatónál olvadt be) — a farok a
    13-ast nevezi meg, nem a `12.1`-et."""
    problems = []
    root = _rs_repo(ctx, merged=False, pr="yes")
    r = script(ctx, "phase-close.py", "--phase", "09b", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    _rs_check(r, problems, "09b")
    if "@specs/cycle-12.1" in (r.stdout or ""):
        problems.append("09b: a lezárt 12.1-et nevezi meg")
    return done(ctx, problems)


def _pcl_resume_09a_centralized(ctx):
    """Központosított `09a` egy hibajavító ciklus végén: a farok az `/as-finish-pr` (a PR még nem
    olvadt be) — a felfüggesztett ciklus folytatását a `09c` adja, nem a `09a`."""
    problems = []
    root = _rs_repo(ctx, merged=False, pr="yes", sdd="centralized")
    r = script(ctx, "phase-close.py", "--phase", "09a", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    expect(r, 0, f"/as-finish-pr input: @{RS_BUG}", problems=problems, label="09a központi")
    if "/as-synchronize" in (r.stdout or ""):
        problems.append("09a központi: a folytatás-farok a beolvasztás előtt jelent meg")
    return done(ctx, problems)


def _pcl_resume_09c(ctx):
    """`09c` (a szolgáltatónál beolvasztott PR után): a `12.1` ága a helyi fő ágba nincs beolvasztva
    (squash a szolgáltatónál) — a farok a felfüggesztett 13-ast nevezi meg, nem a `12.1`-et."""
    problems = []
    root = _rs_repo(ctx, merged=False, pr="yes", sdd="centralized")
    r = script(ctx, "phase-close.py", "--phase", "09c", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    _rs_check(r, problems, "09c")
    if "@specs/cycle-12.1" in (r.stdout or ""):
        problems.append("09c: a lezárt 12.1-et nevezi meg")
    return done(ctx, problems)


def _pcl_resume_09a_isolated(ctx):
    """Izolált `09a`: a farok változatlan (`/as-merge`)."""
    problems = []
    root = _rs_repo(ctx, merged=False, pr="yes")
    r = script(ctx, "phase-close.py", "--phase", "09a", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    expect(r, 0, f"/as-merge input: @{RS_BUG}", problems=problems, label="09a izolált")
    if "/as-synchronize" in (r.stdout or ""):
        problems.append("09a izolált: a folytatás-farok jelent meg")
    return done(ctx, problems)


def _pcl_resume_09c_ci(ctx):
    """CI-futásban (`AS_CI_RUN=1`) a `09c` folytatás-farka a parancsot adja, a kérdés sorát nem."""
    problems = []
    root = _rs_repo(ctx, merged=False, pr="yes", sdd="centralized")
    r = script(ctx, "phase-close.py", "--phase", "09c", "--result", "pass", "--cycle", RS_BUG, cwd=root,
               env={"AS_CI_RUN": "1"})
    _rs_check(r, problems, "09c CI", question=False)
    return done(ctx, problems)


def _pcl_resume_worktree(ctx):
    """A felfüggesztett ág egy másik munkafában áll: a `cd` sora, kérdés nélkül."""
    problems = []
    root = _rs_repo(ctx)
    wt = ctx.workdir / "wt13"
    git(root, "worktree", "add", "-q", str(wt), "feature/cycle-13-x")
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    _rs_check(r, problems, "munkafa", question=False)
    if f"cd {wt}" not in (r.stdout or ""):
        problems.append(f"munkafa: nincs `cd {wt}` sor — {(r.stdout or '').strip()[-240:]}")
    if "git switch" in (r.stdout or ""):
        problems.append(f"munkafa: `git switch` blokk áll — {(r.stdout or '').strip()[-240:]}")
    return done(ctx, problems)


def _pcl_resume_switch(ctx):
    """A fő ágon állva a farok kimondja, hogy a szinkron előtt át kell váltani, és a `git switch <ág>`
    blokkot a `/clear` sora előtt adja (az utolsó sor a kérdés marad); a felfüggesztett ciklus ágán
    állva nincs váltás-sor és `git switch` blokk."""
    keys = _rs_keys()
    problems = []
    root = _rs_repo(ctx)
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    _rs_check(r, problems, "fő ág")
    out = r.stdout or ""
    switch = keys["pc_resume_switch"].split("`")[0]
    block = "```\ngit switch feature/cycle-13-x\n```"
    clear = keys["pc_clear"].split("`")[0]
    if switch not in out or "`main`" not in out or block not in out:
        problems.append(f"fő ág: nincs váltás-sor vagy `git switch` blokk — {out.strip()[-300:]}")
    elif clear in out and out.index(block) > out.index(clear):
        problems.append("fő ág: a `git switch` blokk a `/clear` sora után áll")
    git(root, "switch", "-q", "feature/cycle-13-x")
    rep = root / RS_BUG / "bugfix-01" / "bug-report.md"
    rep.parent.mkdir(parents=True)
    rep.write_text(git(root, "show", f"main:{RS_BUG}/bugfix-01/bug-report.md").stdout, encoding="utf-8")
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    _rs_check(r, problems, "felfüggesztett ág")
    if switch in (r.stdout or "") or "git switch" in (r.stdout or ""):
        problems.append(f"felfüggesztett ág: váltás-sor áll — {(r.stdout or '').strip()[-240:]}")
    return done(ctx, problems)


def _pcl_resume_other_open(ctx):
    """Egy nyitott `12.2` hibajavító ciklus a felfüggesztett 13-as előtt (a `12.1` mezője fázis
    nélkül): a farok a `12.2`-t nevezi meg, és kimondja, hogy a 13-as még vár."""
    keys = _rs_keys()
    problems = []
    root = _rs_repo(ctx, field="cycle-13-x", other_bugfix=True)
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    expect(r, 0, "/as-synchronize input: @specs/cycle-12.2_bugfix_y", "`cycle-13-x`",
           keys["pc_resume_wait"].split("(")[0], problems=problems, label="másik nyitott")
    if "@specs/cycle-13-x" in (r.stdout or ""):
        problems.append("másik nyitott: a 13-as szinkronját adja")
    return done(ctx, problems)


def _pcl_no_suspended(ctx):
    """A `Felfüggesztett ciklus` mező `—`: a mai farok (a roadmap következő ciklusa)."""
    problems = []
    root = _rs_repo(ctx, field="—")
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    expect(r, 0, "/as-write-spec input: @specs/roadmap.md, ciklus: cycle-13", problems=problems, label="mező —")
    if "/as-synchronize" in (r.stdout or ""):
        problems.append("mező —: a folytatás-farok jelent meg")
    return done(ctx, problems)


def _pcl_resume_novcs(ctx):
    """Verziókezelő nélkül (`09`, az `n/a` ág vége): a munkafa `suspended.md`-je → a szinkron
    parancsa, a várható lépés, kérdés nélkül."""
    problems = []
    root = project(ctx, conventions(vcs=False, pr="n/a"), vcs=False, files={
        "specs/roadmap.md": RS_ROADMAP,
        f"{RS_SUSP}/spec.md": "# Spec\n\n**Státusz:** Kész\n",
        f"{RS_SUSP}/analyze/analyze-report.md": "# Analízis\n\n**Státusz:** PASS\n",
        f"{RS_SUSP}/suspended.md": "# Felfüggesztve\n",
        f"{RS_BUG}/bugfix-01/bug-report.md": "# Hibajegy 01\n\n**Státusz:** Bedolgozva\n"
                                             "**Felfüggesztett ciklus:** cycle-13-x · — · 06-implement\n"})
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", RS_BUG, cwd=root)
    _rs_check(r, problems, "No-VCS", question=False)
    return done(ctx, problems)


def _pcl_cycle_end_novcs(phase):
    def run(ctx):
        """A `PR submission: n/a` (verziókezelő nélkül) ciklusvége: `/as-merge-deploy-test`, `exit 0`."""
        problems = []
        c = "specs/cycle-01-x"
        root = project(ctx, conventions(vcs=False, pr="n/a"), vcs=False, cycle="cycle-01-x")
        r = script(ctx, "phase-close.py", "--phase", phase, "--result", "pass", "--cycle", c, cwd=root)
        expect(r, 0, f"/as-merge-deploy-test input: @{c}", problems=problems, label=f"{phase} n/a")
        return done(ctx, problems)
    return run


def _pcl_cycle_end_invalid(ctx):
    """Érvénytelen `PR submission` érték: továbbra is `exit 2`, a megengedett értékek közt az `n/a`."""
    problems = []
    root = project(ctx, conventions(pr="talán"), cycle="cycle-01-x")
    r = script(ctx, "phase-close.py", "--phase", "08", "--result", "pass", "--cycle", "specs/cycle-01-x", cwd=root)
    expect(r, 2, "PR submission", "`n/a`", problems=problems, label="érvénytelen")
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


def _phase_close_effort(ctx):
    """Copilot-telepítésben (a scriptek mellett `phase-effort.json`) a szintváltásnál az
    újraindítás sora áll a `/clear` helyett (`01` → `02`: high; `03b` → `04`: medium;
    `09b` → a spec: high), szintváltás nélkül a `/clear` (`04` → `05`, `02` → `03a`); a fájl
    nélkül (Claude) mindig a `/clear`."""
    import json as _json
    import shutil
    base = ctx.workdir / "keret"
    tools = base / "scripts"
    shutil.copytree(SCRIPTS, tools, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(SCRIPTS.parent / "lang", base / "lang")
    (tools / "phase-close-links.json").write_text("{}\n", encoding="utf-8")   # a telepített alak
    c = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x",
                   files={"specs/roadmap.md": "# Roadmap\n\n## Cycle 01 — x ✅\n\n## cycle-02 — y\n", f"{c}/spec.md": "# S\n"},
                   branch="feature/cycle-01-x")

    def close(phase):
        return ctx.run([sys.executable, str(tools / "phase-close.py"), "--phase", phase, "--result", "pass",
                        "--cycle", c], cwd=root, env=dict(os.environ, **GIT_ENV), stdin_devnull=True, timeout=60)
    CLEAR = "a kontextus kiürítéséhez"      # a `/clear` sor (pc_clear)
    problems = []
    for phase in ("01", "04"):
        r = close(phase)
        if r.returncode != 0 or CLEAR not in r.stdout or "copilot --model" in r.stdout:
            problems.append(f"Claude ({phase}): rc={r.returncode} — {r.stdout.strip()[-200:]}")
    (tools / "phase-effort.json").write_text(_json.dumps({
        "session": {"model": "claude-haiku-5.5"},
        "phase_effort": {"default": "medium", "as-write-spec": "high", "as-write-code-plan": "high",
                         "as-write-test-plan": "high"}}), encoding="utf-8")
    want = {"01": "--reasoning-effort high", "03b": "--reasoning-effort medium", "09b": "--reasoning-effort high",
            "04": None, "02": None}
    for phase, needle in want.items():
        r = close(phase)
        out = r.stdout
        if r.returncode != 0:
            problems.append(f"{phase}: rc={r.returncode} — {(out + r.stderr).strip()[-200:]}")
        elif needle and (f"copilot --model claude-haiku-5.5 {needle}" not in out or CLEAR in out):
            problems.append(f"{phase}: nincs újraindító sor ({needle}) — {out.strip()[-200:]}")
        elif not needle and ("copilot --model" in out or CLEAR not in out):
            problems.append(f"{phase}: szintváltás nélkül a /clear kell — {out.strip()[-200:]}")
    return done(ctx, problems)


def _gate_issues(ctx):
    """`improvement-gate.py issues`: a fejléc `Forrás:` sorának URL-jei; hibás elem → `exit 1`;
    sor nélkül üres kimenet, `exit 0`; nem létező lista → `exit 2`."""
    root = ctx.workdir / "repo"
    cyc = root / "improvements" / "improvement-cycles"
    cyc.mkdir(parents=True)
    head = "# `list90` — x\n\n> **Állapot:** `Specifikáció alatt` (2026-10-13) — x\n> **Branch:** `improve-list90`\n"
    (cyc / "improve-list90.md").write_text(
        head + "> **Forrás:** https://github.com/o/r/issues/1, https://github.com/o/r/issues/22\n", encoding="utf-8")
    (cyc / "improve-list91.md").write_text(head + "> **Forrás:** https://github.com/o/r/pull/3\n", encoding="utf-8")
    (cyc / "improve-list92.md").write_text(head, encoding="utf-8")
    gate = ROOT / "improvements" / "scripts" / "improvement-gate.py"

    def run(arg):
        return ctx.run([sys.executable, str(gate), "--root", str(root), "issues", arg],
                       stdin_devnull=True, timeout=60)
    problems = []
    r = run("list90")
    if r.returncode != 0 or r.stdout.split() != ["https://github.com/o/r/issues/1", "https://github.com/o/r/issues/22"]:
        problems.append(f"jó sor: rc={r.returncode} — {r.stdout!r}")
    r = run("list91")
    if r.returncode != 1 or "ZÁR" not in r.stdout:
        problems.append(f"hibás URL: rc={r.returncode} — {r.stdout!r}")
    r = run("list92")
    if r.returncode != 0 or r.stdout.strip():
        problems.append(f"sor nélkül: rc={r.returncode} — {r.stdout!r}")
    r = run("list93")
    if r.returncode != 2:
        problems.append(f"nem létező lista: rc={r.returncode}")
    return done(ctx, problems)


def _gate_next_number_branches(ctx):
    """`improvement-gate.py next-number` a be nem olvasztott köröket is számolja: a munkafán csak
    a `list98`, egy `improve-list99` ágon a `list99` listája → `100`; `--under 99` → `99.1`; egy
    távoli `feature/improve-list120` ág neve (lista nélkül) → `121`."""
    root = ctx.workdir / "repo"
    cyc = root / "improvements" / "improvement-cycles"
    cyc.mkdir(parents=True)
    gate = ROOT / "improvements" / "scripts" / "improvement-gate.py"
    head = "# `list{n}` — x\n\n> **Állapot:** `Specifikáció alatt` (2026-12-05) — x\n> **Branch:** `improve-list{n}`\n"
    git(root, "init", "-q", "-b", "main")
    (cyc / "improve-list98.md").write_text(head.format(n=98), encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    git(root, "switch", "-q", "-c", "work-99")
    (cyc / "improve-list99.md").write_text(head.format(n=99), encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "docs: improve-list99 — felvétel")
    git(root, "branch", "-q", "-m", "improve-list99")
    git(root, "switch", "-q", "main")

    def run(*args):
        return ctx.run([sys.executable, str(gate), "--root", str(root), "next-number", *args],
                       stdin_devnull=True, timeout=60)
    problems = []
    r = run()
    if r.returncode != 0 or r.stdout.strip() != "100":
        problems.append(f"ágon álló list99: rc={r.returncode} — {r.stdout!r} (várt 100)")
    r = run("--under", "99")
    if r.returncode != 0 or r.stdout.strip() != "99.1":
        problems.append(f"--under 99: rc={r.returncode} — {r.stdout!r} (várt 99.1)")
    git(root, "update-ref", "refs/remotes/origin/feature/improve-list120", "HEAD")
    r = run()
    if r.returncode != 0 or r.stdout.strip() != "121":
        problems.append(f"távoli ág neve: rc={r.returncode} — {r.stdout!r} (várt 121)")
    return done(ctx, problems)


def _gate_bilingual(ctx):
    """A kétnyelvű kapu és állapot-tábla: egy angol fejlécű (`Status:`, `Source:`, angol státusz és
    commit-tárgyak) és egy magyar lista egyszerre — az `improvement-status.py --check`, a
    `can-implement`, a `can-merge` és az `issues` mindkettőt olvassa; az angol listán egy nyitott
    kérdés (a `-tasks.md` `Specification` szakaszában `[ ]` `Q…`, vagy `| open |` a Questions
    szakaszban) mellett a `can-implement` zár; a tábla angol státuszt mutat a magyar listánál is."""
    import json as _json
    root = ctx.workdir / "repo"
    cyc = root / "improvements" / "improvement-cycles"
    cyc.mkdir(parents=True)
    scripts = root / "improvements" / "scripts"
    scripts.mkdir(parents=True)
    for name in ("improvement-gate.py", "improvement-status.py"):
        shutil.copy2(ROOT / "improvements" / "scripts" / name, scripts / name)
    gate, status = scripts / "improvement-gate.py", scripts / "improvement-status.py"
    git(root, "init", "-q", "-b", "main")
    (root / ".gitignore").write_text("/tests/results/\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")

    en_list = ("# `list90` — an English round\n\n> **Status:** `{st}` (2026-12-05) — x\n> **Branch:** `improve-list90`\n"
               "> **Source:** https://github.com/o/r/issues/7\n\n## 4. Questions\n\n| # | question | state | answer |\n"
               "|---|---|---|---|\n| `Q1` | which one? | {q} | — |\n\n## 6. Acceptance tests\n\n### 6.1 Testing\n\n"
               "```framework-test\ntype: auto\nskip_exemptions: []\n```\n\n## 7. Log\n\n- 2026-12-05 — intake\n")
    en_tasks = "# x\n\n## B. Specification\n\n- [{b}] `Q1` — which one\n\n## C. Execution\n\n- [{c}] `P1` — x\n"
    hu_list = ("# `list91` — magyar kör\n\n> **Állapot:** `{st}` (2026-12-05) — x\n> **Branch:** `improve-list91`\n"
               "> **Forrás:** https://github.com/o/r/issues/8\n\n## 4. Kérdések\n\n| # | kérdés | állapot | válasz |\n"
               "|---|---|---|---|\n| `Q1` | melyik? | lezárva | az `open` szó itt nem számít |\n\n## 7. Napló\n\n- 2026-12-05 — felvétel\n")
    hu_tasks = "# x\n\n## B. Specifikáció\n\n- [x] `Q1` — melyik\n\n## C. Végrehajtás\n\n- [{c}] `P1` — x\n"

    def write(st_en="In specification", q="closed", b="x", c=" ", st_hu="Specifikáció alatt", c_hu=" "):
        (cyc / "improve-list90.md").write_text(en_list.format(st=st_en, q=q), encoding="utf-8")
        (cyc / "improve-list90-tasks.md").write_text(en_tasks.format(b=b, c=c), encoding="utf-8")
        (cyc / "improve-list91.md").write_text(hu_list.format(st=st_hu), encoding="utf-8")
        (cyc / "improve-list91-tasks.md").write_text(hu_tasks.format(c=c_hu), encoding="utf-8")
        return ctx.run([sys.executable, str(status), "--root", str(root)], stdin_devnull=True, timeout=60)

    def commit(msg):
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", msg)

    def gate_run(*args):
        return ctx.run([sys.executable, str(gate), "--root", str(root), *args], stdin_devnull=True, timeout=60)
    problems = []
    write()
    commit("docs: improve-list90 — intake")
    write(st_en="Ready for implementation", st_hu="Végrehajtásra kész")
    commit("docs: improve-list90 — validated, Ready for implementation")
    commit_hu = "docs: improve-list91 — validálva, Végrehajtásra kész"
    git(root, "commit", "-q", "--allow-empty", "-m", commit_hu)
    r = ctx.run([sys.executable, str(status), "--root", str(root), "--check"], stdin_devnull=True, timeout=60)
    if r.returncode != 0:
        problems.append(f"status --check: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-300:]}")
    table = (root / "improvements" / "improvement-status.md").read_text(encoding="utf-8")
    if table.count("`Ready for implementation` (2026-12-05)") != 2 or "Végrehajtásra kész" in table \
            or "| round | title | status |" not in table:
        problems.append("a tábla: két `Ready for implementation` sor kell (a magyar listánál is), angol feliratokkal")
    for name in ("list90", "list91"):
        r = gate_run("can-implement", name)
        if r.returncode != 0:
            problems.append(f"can-implement {name}: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-300:]}")
    r = gate_run("issues", "list90")
    if r.returncode != 0 or r.stdout.split() != ["https://github.com/o/r/issues/7"]:
        problems.append(f"issues list90 (Source:): rc={r.returncode} — {r.stdout!r}")
    r = gate_run("issues", "list91")
    if r.returncode != 0 or r.stdout.split() != ["https://github.com/o/r/issues/8"]:
        problems.append(f"issues list91 (Forrás:): rc={r.returncode} — {r.stdout!r}")
    # nyitott kérdés az angol listán: a `-tasks.md` Specification szakasza, majd a Questions `open` cellája
    for label, kw in (("Specification [ ] Q1", {"b": " "}), ("Questions | open |", {"q": "open"})):
        write(st_en="Ready for implementation", st_hu="Végrehajtásra kész", **kw)
        commit("docs: improve-list90 — validated, Ready for implementation")
        r = gate_run("can-implement", "list90")
        if r.returncode != 1 or "Q1" not in r.stdout:
            problems.append(f"nyitott kérdés ({label}): rc={r.returncode} (várt 1) — {r.stdout.strip()[-200:]}")
    # a végrehajtás nyomai angolul: `In implementation`, pipa, a Log új sora → a can-implement átenged
    write(st_en="Ready for implementation", st_hu="Végrehajtásra kész")
    commit("docs: improve-list90 — validated, Ready for implementation")
    write(st_en="In implementation", c="x", st_hu="Végrehajtásra kész")
    with open(cyc / "improve-list90.md", "a", encoding="utf-8") as fh:
        fh.write("- 2026-12-05 — P1 done\n")
    r = gate_run("can-implement", "list90")
    if r.returncode != 0:
        problems.append(f"In implementation + Log sor: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-300:]}")
    # can-merge: `Implementation done`, the Execution section ticked, a green targeted run
    write(st_en="Implementation done", c="x", st_hu="Végrehajtás kész", c_hu="x")
    commit("docs: improve-list90 — Implementation done")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    base = git(root, "merge-base", "HEAD", "main").stdout.strip()
    for n in ("90", "91"):
        run = root / "tests" / "results" / f"20261205T10000{n[-1]}Z-targeted"
        run.mkdir(parents=True)
        (run / "summary.json").write_text(_json.dumps({
            "type": "targeted", "valid_for_closure": True, "exit_code": 0, "commit": head, "dirty": [],
            "layers": ["T0", "T1", "T1p"], "targeted": {"base": base, "head": head, "files": []},
            "plan": {"path": f"improvements/improvement-cycles/improve-list{n}.md", "type": "targeted"}}),
            encoding="utf-8")
    for name in ("list90", "list91"):
        r = gate_run("can-merge", name)
        if r.returncode != 0:
            problems.append(f"can-merge {name}: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-300:]}")
    return done(ctx, problems)


def _gate_doc_check(ctx):
    """E33 — `improvement-gate.py doc-check`: a decision without a row in section 9 → `exit 1` naming it (a range
    `L90-D1`–`L90-D2` and a bare `D2` count); `can-implement` stops the same way; `can-merge` stops when the page of an
    affected row did not change in the round's diff, a `not affected` row is skipped; a closed round is not
    measured; list38 itself is green."""
    root = ctx.workdir / "repo"
    cyc = root / "improvements" / "improvement-cycles"
    cyc.mkdir(parents=True)
    scripts = root / "improvements" / "scripts"
    scripts.mkdir(parents=True)
    for name in ("improvement-gate.py", "improvement-status.py"):
        shutil.copy2(ROOT / "improvements" / "scripts" / name, scripts / name)
    gate, status = scripts / "improvement-gate.py", scripts / "improvement-status.py"
    (root / "docs").mkdir()
    (root / "docs" / "a.md").write_text("# A\n", encoding="utf-8")
    (root / "docs" / "b.md").write_text("# B\n", encoding="utf-8")
    (root / ".gitignore").write_text("/tests/results/\n", encoding="utf-8")
    git(root, "init", "-q", "-b", "main")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    git(root, "checkout", "-q", "-b", "improve-list90")

    def write(st, rows):
        (cyc / "improve-list90.md").write_text(
            f"# `list90` — x\n\n> **Állapot:** `{st}` (2026-12-10) — x\n> **Branch:** `improve-list90`\n\n"
            "## 3. Döntések\n\n- **`L90-D1` — egy.** x\n- **`L90-D2` — kettő.** x\n- **`L90-D3` — három.** x\n\n"
            "## 4. Kérdések\n\nnincs\n\n## 7. Napló\n\n- 2026-12-10 — x\n\n## 9. Dokumentáció\n\n"
            "| Oldal | Szakasz | Változás | Döntés |\n|---|---|---|---|\n" + rows, encoding="utf-8")
        (cyc / "improve-list90-tasks.md").write_text("# x\n\n## C. Végrehajtás\n\n- [x] P1 — x\n", encoding="utf-8")
        ctx.run([sys.executable, str(status), "--root", str(root)], stdin_devnull=True, timeout=60)

    def run(*args):
        return ctx.run([sys.executable, str(gate), "--root", str(root), *args], stdin_devnull=True, timeout=60)
    problems = []
    two = "| `docs/a.md` | x | új bekezdés | `L90-D1`–`L90-D2` |\n"
    write("Specifikáció alatt", two)
    r = run("doc-check", "list90")
    if r.returncode != 1 or "L90-D3" not in r.stdout or "L90-D2" in r.stdout:
        problems.append(f"doc-check, D3 missing: rc={r.returncode} — {r.stdout.strip()[-200:]}")
    write("Specifikáció alatt", "| `docs/a.md` | x | új bekezdés | `L90-D1`, `D2` |\n")
    r = run("doc-check", "list90")
    if r.returncode != 1 or "L90-D3" not in r.stdout:
        problems.append(f"doc-check, bare D2: rc={r.returncode} — {r.stdout.strip()[-200:]}")
    write("Végrehajtásra kész", two)
    r = run("can-implement", "list90")
    if r.returncode != 1 or "L90-D3" not in r.stdout:
        problems.append(f"can-implement, D3 missing: rc={r.returncode} — {r.stdout.strip()[-200:]}")
    full = two + "| `docs/b.md` | x | **mért: nem érintett** | `L90-D3` |\n"
    write("Specifikáció alatt", full)
    r = run("doc-check", "list90")
    if r.returncode != 0:
        problems.append(f"doc-check, every row: rc={r.returncode} — {r.stdout.strip()[-200:]}")
    write("Végrehajtás kész", full)
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "docs: improve-list90 — Végrehajtás kész")
    r = run("can-merge", "list90")
    if r.returncode != 1 or "docs/a.md" not in r.stdout or "docs/b.md" in r.stdout:
        problems.append(f"can-merge, page unchanged: rc={r.returncode} — {r.stdout.strip()[-300:]}")
    (root / "docs" / "a.md").write_text("# A\n\nnew\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "feat: improve-list90 P1 — x")
    r = run("can-merge", "list90")
    if "docs/a.md" in r.stdout:
        problems.append(f"can-merge, page changed: still named — {r.stdout.strip()[-300:]}")
    write("Master merge kész", two)
    r = run("doc-check", "list90")
    if r.returncode != 0:
        problems.append(f"doc-check, a closed round: rc={r.returncode} — {r.stdout.strip()[-200:]}")
    r = ctx.run([sys.executable, str(ROOT / "improvements" / "scripts" / "improvement-gate.py"), "--root", str(ROOT),
                 "doc-check", "list38"], stdin_devnull=True, timeout=60)
    if r.returncode != 0:
        problems.append(f"doc-check list38: rc={r.returncode} — {r.stdout.strip()[-300:]}")
    return done(ctx, problems)


def _gate_can_merge_plan_type(ctx):
    """`improvement-gate.py can-merge` by the plan's type: a full-matrix `auto` run does not
    close a round (`exit 1`, "not a targeted run"); with `type: targeted` (and the old
    `type: auto`) a green targeted run whose base is the round's starting commit is enough; a
    targeted run with another base → `exit 1`; a later code change → `exit 1` again; with
    `type: e2e` the targeted run without the end-to-end layer → `exit 1`, with it → `exit 0`."""
    import json as _json
    root = ctx.workdir / "repo"
    cyc = root / "improvements" / "improvement-cycles"
    cyc.mkdir(parents=True)
    scripts = root / "improvements" / "scripts"
    scripts.mkdir(parents=True)
    for name in ("improvement-gate.py", "improvement-status.py"):
        shutil.copy2(ROOT / "improvements" / "scripts" / name, scripts / name)
    gate, status = scripts / "improvement-gate.py", scripts / "improvement-status.py"

    def write_list(kind):
        (cyc / "improve-list90.md").write_text(
            "# `list90` — x\n\n> **Állapot:** `Végrehajtás kész` (2026-10-19) — x\n> **Branch:** `improve-list90`\n\n"
            f"### 6.1 Tesztelés\n\n```framework-test\ntype: {kind}\nskip_exemptions: []\n```\n", encoding="utf-8")
        (cyc / "improve-list90-tasks.md").write_text("# x\n\n## C. Végrehajtás\n\n- [x] P1 — x\n", encoding="utf-8")
        ctx.run([sys.executable, str(status), "--root", str(root)], stdin_devnull=True, timeout=60)
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", f"docs: improve-list90 — {kind}")

    def add_run(name, kind, base=None, layers=("T0", "T1", "T1p")):
        run = root / "tests" / "results" / name
        run.mkdir(parents=True)
        head = git(root, "rev-parse", "HEAD").stdout.strip()
        data = {"type": kind, "valid_for_closure": True, "exit_code": 0, "commit": head, "dirty": [],
                "layers": list(layers),
                "plan": {"path": "improvements/improvement-cycles/improve-list90.md", "type": kind}}
        if base is not None:
            data["targeted"] = {"base": base, "head": head, "files": []}
        (run / "summary.json").write_text(_json.dumps(data), encoding="utf-8")

    def can_merge():
        return ctx.run([sys.executable, str(gate), "--root", str(root), "can-merge", "list90"],
                       stdin_devnull=True, timeout=60)
    git(root, "init", "-q", "-b", "main")
    (root / ".gitignore").write_text("/tests/results/\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    git(root, "checkout", "-q", "-b", "improve-list90")
    problems = []
    base = git(root, "rev-parse", "main").stdout.strip()

    def expect(label, rc, word=None):
        r = can_merge()
        if r.returncode != rc or (word and word not in r.stdout):
            problems.append(f"{label}: rc={r.returncode} (expected {rc}{', ' + repr(word) if word else ''}) — "
                            f"{(r.stdout + r.stderr).strip()[-300:]}")
    write_list("targeted")
    add_run("20261019T100000Z-auto", "auto")
    expect("type: targeted + full auto run", 1, "not a targeted run")
    add_run("20261019T100500Z-targeted", "targeted", base="0" * 40)
    expect("type: targeted + targeted run with another base", 1, "starting commit")
    add_run("20261019T101000Z-targeted", "targeted", base=base)
    expect("type: targeted + targeted run", 0)
    (root / "code.py").write_text("x = 1\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "feat: a later change")
    expect("a later code change after the green run", 1, "code.py")
    write_list("auto")
    add_run("20261019T103000Z-targeted", "targeted", base=base)
    expect("type: auto (old name) + targeted run", 0)
    write_list("e2e")
    add_run("20261019T110000Z-targeted", "targeted", base=base)
    expect("type: e2e + targeted run without E2E", 1, "end-to-end")
    add_run("20261019T120000Z-e2e", "e2e", base=base, layers=("T0", "T1", "T1p", "E2E"))
    expect("type: e2e + targeted run with E2E", 0)
    return done(ctx, problems)

def _gate_release_issues(ctx):
    """`improvement-gate.py release-issues <címke>`: a `<címke>..main` tartományban beolvasztott
    (`Master merge kész`) körök `Forrás:` URL-jei, `<URL>\t<lista>` soronként; a címke előtt
    beolvasztott, a forrás nélküli és a be nem olvasztott kör kimarad; hibás `Forrás:` elem →
    `exit 1`; ismeretlen címke → `exit 2`."""
    root = ctx.workdir / "repo"
    cyc = root / "improvements" / "improvement-cycles"
    cyc.mkdir(parents=True)
    git(root, "init", "-q", "-b", "main")
    (root / "README.md").write_text("x\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")

    def head(n, status, source=None):
        return (f"# `list{n}` — x\n\n> **Állapot:** `{status}` (2026-10-14) — x\n> **Branch:** `improve-list{n}`\n"
                + (f"> **Forrás:** {source}\n" if source else ""))

    def merged_round(n, source=None):
        git(root, "switch", "-q", "-c", f"improve-list{n}")
        (cyc / f"improve-list{n}.md").write_text(head(n, "Végrehajtás kész", source), encoding="utf-8")
        git(root, "add", "-A")
        git(root, "commit", "-q", "-m", f"docs: improve-list{n} — x")
        git(root, "switch", "-q", "main")
        git(root, "merge", "-q", "--no-ff", "-m", f"merge improve-list{n}", f"improve-list{n}")
        (cyc / f"improve-list{n}.md").write_text(head(n, "Master merge kész", source), encoding="utf-8")
        git(root, "commit", "-q", "-am", "chore: improvement-status")

    merged_round(90, "https://github.com/o/r/issues/1")
    git(root, "tag", "v1.0.0")
    merged_round(91, "https://github.com/o/r/issues/2, https://github.com/o/r/issues/3")
    merged_round(92)
    (cyc / "improve-list93.md").write_text(head(93, "Végrehajtás alatt", "https://github.com/o/r/issues/4"),
                                           encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "docs: improve-list93 — felvétel")
    gate = ROOT / "improvements" / "scripts" / "improvement-gate.py"

    def run(tag):
        return ctx.run([sys.executable, str(gate), "--root", str(root), "release-issues", tag],
                       stdin_devnull=True, timeout=60)
    problems = []
    r = run("v1.0.0")
    want = ["https://github.com/o/r/issues/2\timprove-list91", "https://github.com/o/r/issues/3\timprove-list91"]
    if r.returncode != 0 or r.stdout.splitlines() != want:
        problems.append(f"v1.0.0: rc={r.returncode} — {r.stdout!r}")
    r = run("v9.9.9")
    if r.returncode != 2:
        problems.append(f"ismeretlen címke: rc={r.returncode}")
    merged_round(94, "https://github.com/o/r/pull/5")
    r = run("v1.0.0")
    if r.returncode != 1 or "ZÁR" not in r.stdout:
        problems.append(f"hibás Forrás-elem: rc={r.returncode} — {r.stdout!r}")
    return done(ctx, problems)

# ── list-format-check — felsorolások egymás alatt ────────────────────────────

LF_TEXT = (
    "# Terv\n\n"
    "**Szint:** négy szint: (1) unit, (2) integráció, (3) e2e, (4) kézi.\n"   # 3: (1)…(4)
    "- **Szint:** négy szint:\n  1. unit\n  2. integráció\n"                # 4–6: lista, rendben
    "Két út: (a) gyors, (b) alapos.\n"                                     # 7: (a)(b)
    "Lépések: 1) build 2) teszt\n"                                         # 8: 1)2)
    "```\n(1) kódban (2) nem számít\n```\n"                               # 9–11
    "hívd az `f(a)`-t és a `g(b)`-t; (a) önmagában\n"                      # 12: rendben
    "lásd (a), (j); f(1) és f(2)\n"                                         # 13: rendben
    "| eset | (a) x (b) y |\n|---|---|\n| másik | (a) x<br>(b) y |\n"      # 14: cella, 16: <br>
    "- javaslat: (a), mert gyorsabb, mint a (b)\n"                          # 17
    "- javaslat: (a), mert gyorsabb\n"                                      # 18: rendben
)


def _lf_lines(r):
    return sorted(int(line.split(":")[1]) for line in (r.stdout or "").splitlines()
                  if line.startswith("t.md:"))


def _lf_series(ctx):
    """A három jelölő-sorozat, a kódblokk, a `kód`, a táblacella és a `<br>`, a magányos és a
    nem egymást követő jelölő; a teendő a kimenetben."""
    problems = []
    root = ctx.workdir / "lf"
    root.mkdir(parents=True, exist_ok=True)
    (root / "t.md").write_text(LF_TEXT, encoding="utf-8")
    r = script(ctx, "list-format-check.py", "t.md", cwd=root)
    expect(r, 1, "egymás alatti listává", problems=problems, label="találatok")
    if _lf_lines(r) != [3, 7, 8, 14, 17]:
        problems.append(f"a jelölt sorok: {_lf_lines(r)} (várt [3, 7, 8, 14, 17])")
    r = script(ctx, "list-format-check.py", "t.md", "--lines", "t.md:4-6", "--lines", "t.md:9-13",
               cwd=root)
    expect(r, 0, problems=problems, label="--lines a rendben lévő sorokra")
    r = script(ctx, "list-format-check.py", "t.md", "--lines", "t.md:17-18", cwd=root)
    expect(r, 1, problems=problems, label="--lines a javaslat-sorokra")
    if _lf_lines(r) != [17]:
        problems.append(f"--lines 17-18: {_lf_lines(r)} (várt [17])")
    return done(ctx, problems)


def _lf_errors(ctx):
    """`exit 2`: nem olvasható fájl, hibás tartomány; tiszta fájl `exit 0`."""
    problems = []
    root = ctx.workdir / "lf"
    root.mkdir(parents=True, exist_ok=True)
    (root / "ok.md").write_text("# Rendben\n\n- egy\n- kettő\n", encoding="utf-8")
    expect(script(ctx, "list-format-check.py", "ok.md", cwd=root), 0, problems=problems, label="tiszta")
    expect(script(ctx, "list-format-check.py", "nincs.md", cwd=root), 2, "nincs.md",
           problems=problems, label="nem olvasható")
    expect(script(ctx, "list-format-check.py", "ok.md", "--lines", "ok.md:5", cwd=root), 2,
           "--lines", problems=problems, label="hibás tartomány")
    return done(ctx, problems)


def _pcm_list_format(ctx):
    """A fázis-záró kapu csak az új sorokat méri: egy korábban commitolt egybeírt sor nem
    állít meg, egy új igen (commit nélkül, a teendővel); a bontás után a commit átmegy."""
    problems = []
    root, c = _pcm_repo(ctx)
    spec = root / c / "spec.md"
    spec.write_text("# Spec\n\nRégi: (1) egy (2) kettő\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "régi sor")
    spec.write_text(spec.read_text(encoding="utf-8") + "\nÚj bekezdés, felsorolás nélkül.\n",
                    encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    if r.returncode != 0 or _subject(root) != "cycle-01: 02-spec":
        problems.append(f"régi sor: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    spec.write_text(spec.read_text(encoding="utf-8") + "\n**Szint:** (1) unit, (2) e2e.\n",
                    encoding="utf-8")
    (root / c / "spec-questions.md").write_text("# K\n\n- [ ] K01 — Melyik? · (a) x · (b) y\n",
                                               encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    expect(r, 1, f"{c}/spec.md:", f"{c}/spec-questions.md:3", "phase-commit.py --phase 02",
           problems=problems, label="új egybeírt sor")
    if f"{c}/spec.md:3" in (r.stdout or ""):
        problems.append("a régi (commitolt) sor is jelölve")
    if git(root, "rev-parse", "HEAD").stdout.strip() != head:
        problems.append("megállásnál commit készült")
    text = spec.read_text(encoding="utf-8").replace("**Szint:** (1) unit, (2) e2e.",
                                                    "**Szint:**\n\n1. unit\n2. e2e")
    spec.write_text(text, encoding="utf-8")
    (root / c / "spec-questions.md").write_text("# K\n\n- [ ] K01 — Melyik?\n  - (a) x\n  - (b) y\n",
                                               encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c)
    if r.returncode != 0 or _subject(root) != "cycle-01: 02-spec" \
            or git(root, "rev-parse", "HEAD").stdout.strip() == head:
        problems.append(f"a bontás után: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-240:]}")
    return done(ctx, problems)


# ── a visszaküldés gépi őre (`NX4`) ───────────────────────────────────────────

NX_SPEC = ("# Cycle 01 — visszaküldött tételek\n\n"
           "- [{m}] N01 — forrás: 03b (teszt-terv), 2026-10-14 · célfázis: 02{note}\n"
           "  - **Mi hiányzik:**\n    - a `DoD-07`-hez nincs teszteset\n"
           "  <!-- nx: 03b→02 batch=1 -->\n")
NX_PLAN = ("# Cycle 01 — visszaküldött tételek\n\n"
           "- [ ] N01 — forrás: 04 (feladatlista), 2026-10-14 · célfázis: 03b\n"
           "  - **Mi hiányzik:**\n    - a `TS-02` futtatási sora\n"
           "  <!-- nx: 04→03b batch=1 -->\n")


def _nx_state(ctx):
    """Egy `03b` utáni ciklus (hu, `tests/t0-data/after-03b-hu`) eldobható git-tárolóban: a
    terv mindkét kapuja zöld."""
    root = ctx.workdir / "proj"
    shutil.copytree(ROOT / "tests" / "t0-data" / "after-03b-hu", root)
    git(root, "init", "-q", "-b", "feature/cycle-01-slugify")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 03b-test-plan")
    return root, "specs/cycle-01-slugify"


def _ag_tools_run(ctx, training, root, *args):
    tools = _ta_tools(ctx, training)
    return ctx.run([sys.executable, str(tools / "analyze-gate-check.py"), *args], cwd=root, stdin_devnull=True,
                   timeout=120)


def _ag_training_stamp(ctx):
    """E16 — the stamp of the training planning gate: after a `--plan-only` PASS the next call (the same or a
    narrower mode) on documents whose body did not change does not measure again (`exit 0`, the stamp line) —
    even after the phase rewrote the status line; one changed byte of the body → it measures again. In a
    production installation it always measures and writes no stamp."""
    problems = []
    root, c = _nx_state(ctx)
    stamp = root / c / "analyze" / "gate-stamp.json"
    reused = "a kapu nem mér újra"
    r = _ag_tools_run(ctx, False, root, c, "--plan-only")
    expect(r, 0, problems=problems, label="production: first run")
    r = _ag_tools_run(ctx, False, root, c, "--plan-only")
    if stamp.exists() or reused in r.stdout:
        problems.append("production: a stamp was written or used")
    r = _ag_tools_run(ctx, True, root, c, "--plan-only")
    expect(r, 0, problems=problems, label="training: first run")
    if not stamp.is_file():
        problems.append("training: no stamp after a PASS")
    plan = root / c / "plan.md"
    text = plan.read_text(encoding="utf-8")
    plan.write_text(re.sub(r"(?m)^\*\*Státusz:\*\*.*$", "**Státusz:** átírva", text, count=1), encoding="utf-8")
    for mode in ("--plan-only", "--plan-code-only"):
        r = _ag_tools_run(ctx, True, root, c, mode)
        if r.returncode != 0 or reused not in r.stdout:
            problems.append(f"training: {mode} on an unchanged body measured again (rc={r.returncode})")
    plan.write_text(plan.read_text(encoding="utf-8") + "\nx\n", encoding="utf-8")
    r = _ag_tools_run(ctx, True, root, c, "--plan-only")
    if reused in r.stdout:
        problems.append("training: a changed body was not measured again")
    return done(ctx, problems)


def _ag_training_demote(ctx):
    """E17 — the two-level training profile: in a planning call of a training installation a rule outside
    `TRAINING_BLOCKING` (FT1, an open assumption) is `Suggested` and does not block; the full-profile run
    (as the training `05` measures, here `--verbose`) blocks on it; a `TRAINING_BLOCKING` rule (R1) blocks in both;
    a production installation blocks on both, as before."""
    problems = []
    root, c = _nx_state(ctx)
    spec = root / c / "spec.md"
    base = spec.read_text(encoding="utf-8")
    spec.write_text(base + "\n## Feltevések (jóváhagyandó)\n\n- [ ] FT-01 — x\n", encoding="utf-8")
    r = _ag_tools_run(ctx, True, root, c, "--plan-only")
    expect(r, 0, problems=problems, label="training planning: FT1 demoted")
    if "## Suggested" not in r.stdout or "FT1" not in r.stdout:
        problems.append("training planning: the demoted FT1 is not listed under Suggested")
    for training, label in ((True, "training full profile"), (False, "production")):
        r = _ag_tools_run(ctx, training, root, c, "--plan-only", "--verbose")
        if r.returncode != 1 or "FT1" not in r.stdout:
            problems.append(f"{label}: FT1 does not block (rc={r.returncode})")
    spec.write_text(base + "\nLásd: file:///tmp/x.md\n", encoding="utf-8")
    for training, label in ((True, "training planning"), (False, "production")):
        r = _ag_tools_run(ctx, training, root, c, "--plan-only")
        if r.returncode != 1 or "R1" not in r.stdout:
            problems.append(f"{label}: R1 does not block (rc={r.returncode})")
    return done(ctx, problems)


def _ag_send_back(ctx):
    """`NX4`: a nyitott, a `02`-nek szóló tétel minden terv-módban megállít, a parancs a
    kimenetben; a lezárt tétel nem; a `03b`-nek szóló nyitott tétel mellett a
    `--plan-code-only` átmegy (a `03b` belépője), a `--plan-only` megáll."""
    problems = []
    root, c = _nx_state(ctx)
    r = script(ctx, "analyze-gate-check.py", c, "--plan-only", cwd=root)
    expect(r, 0, problems=problems, label="kiinduló állapot")
    (root / c / "spec-input-from-next.md").write_text(NX_SPEC.format(m=" ", note=""), encoding="utf-8")
    for mode in ("--plan-code-only", "--plan-only"):
        r = script(ctx, "analyze-gate-check.py", c, mode, cwd=root)
        expect(r, 1, "NX4", "N01", "/as-write-spec cycle-01-slugify", problems=problems,
               label=f"nyitott, célfázis 02 ({mode})")
    (root / c / "spec-input-from-next.md").write_text(
        NX_SPEC.format(m="x", note=" → beépítve: spec.md"), encoding="utf-8")
    r = script(ctx, "analyze-gate-check.py", c, "--plan-only", cwd=root)
    expect(r, 0, problems=problems, label="lezárt tétel")
    (root / c / "plan-input-from-next.md").write_text(NX_PLAN, encoding="utf-8")
    r = script(ctx, "analyze-gate-check.py", c, "--plan-code-only", cwd=root)
    expect(r, 0, problems=problems, label="03b-nek szóló tétel, --plan-code-only")
    r = script(ctx, "analyze-gate-check.py", c, "--plan-only", cwd=root)
    expect(r, 1, "NX4", "/as-write-test-plan input: @specs/cycle-01-slugify", problems=problems,
           label="03b-nek szóló tétel, --plan-only")
    return done(ctx, problems)


def _nx_writer(ctx):
    """E5 / E7 — `input-from-next.py`: one `add` with two items is one batch (both items under the same
    machine line number); a new batch of the same pair while the previous one is open → `exit 1` with the
    target phase's command; after the close the second batch goes, the third `add` → `exit 1` with the way
    out (an assumption); a hand-written item → `check` `exit 1`, and the gate `NX6` (`Must fix`, the fix in
    the text); an invalid direction → `exit 2`; in a training installation every `add` → `exit 1`, and no
    file is written."""
    problems = []
    root, c = _nx_state(ctx)
    normal, training = _ta_tools(ctx, False), _ta_tools(ctx, True)
    items = ctx.workdir / "items.json"
    one = ctx.workdir / "one.json"
    items.write_text(json.dumps([
        {"missing": ["a `DoD-07`-hez nincs teszteset"], "refs": ["DoD-07"], "waits": "egy teszteset a spec-ben"},
        {"missing": ["a `TS-12` elvárt eredménye nem eldönthető"], "refs": ["TS-12"], "waits": "konkrét érték"},
    ]), encoding="utf-8")
    one.write_text(json.dumps([{"missing": "a `DoD-09` mérőszáma", "waits": "egy szám"}]), encoding="utf-8")
    spec_nx = root / c / "spec-input-from-next.md"

    def nx(tools, *a):
        return ctx.run([sys.executable, str(tools / "input-from-next.py"), *a], cwd=root, stdin_devnull=True,
                       timeout=60)

    def add(tools, src, tgt, path):
        return nx(tools, "add", "--cycle", c, "--from", src, "--to", tgt, "--items-file", str(path),
                  "--date", "2026-12-09")

    r = add(training, "03b", "02", items)
    expect(r, 1, "Gyakorló módban nincs visszaküldés", problems=problems, label="training add")
    if spec_nx.exists():
        problems.append("training add wrote the file")
    r = add(normal, "03b", "02", items)
    expect(r, 0, "N01, N02", "1. kötege", "/as-write-spec cycle-01-slugify", problems=problems, label="first batch")
    text = spec_nx.read_text(encoding="utf-8") if spec_nx.is_file() else ""
    if text.count("<!-- nx: 03b→02 batch=1 -->") != 2 or "célfázis: 02" not in text or "`DoD-07`" not in text:
        problems.append(f"first batch, the file: {text[:400]!r}")
    r = add(normal, "03b", "02", one)
    expect(r, 1, "még nyitott tétel van (N01, N02)", "/as-write-spec", problems=problems, label="previous batch open")
    for nid in ("N01", "N02"):
        r = nx(normal, "close", "--cycle", c, "--id", nid, "--note", "spec.md DoD")
        expect(r, 0, f"{nid} lezárva", problems=problems, label=f"close {nid}")
    r = add(normal, "03b", "02", one)
    expect(r, 0, "N03", "2. kötege", problems=problems, label="second batch")
    r = nx(normal, "close", "--cycle", c, "--id", "N03", "--note", "elvetve", "--rejected")
    expect(r, 0, "elvetve", problems=problems, label="close N03 rejected")
    r = add(normal, "03b", "02", one)
    expect(r, 1, "elérte a visszaküldési korlátot", "feltevés", "ne próbálkozz újra", problems=problems,
           label="third batch over the limit")
    if spec_nx.read_text(encoding="utf-8").count("<!-- nx:") != 3:
        problems.append("the refused batch changed the file")
    r = nx(normal, "status", "--cycle", c)
    expect(r, 0, "03b→02: 2/2 köteg; nyitott: —", problems=problems, label="status")
    r = add(normal, "02", "03a", one)
    expect(r, 2, "Érvénytelen irány", problems=problems, label="invalid direction")
    r = nx(normal, "check", "--cycle", c)
    expect(r, 0, "rendben", problems=problems, label="check clean")
    with spec_nx.open("a", encoding="utf-8") as fh:
        fh.write("\n- [ ] N04 — forrás: 03a (kód-terv), 2026-12-09 · célfázis: 02\n  - **Mi hiányzik:**\n    - x\n")
    r = nx(normal, "check", "--cycle", c)
    expect(r, 1, "kézzel írt visszaküldött tétel", "N04", problems=problems, label="check hand-written")
    r = _ag_tools_run(ctx, False, root, c, "--plan-only")
    expect(r, 1, "NX6", "N04", "input-from-next.py add", problems=problems, label="gate NX6")
    return done(ctx, problems)

def _nx_rule_texts(ctx):
    """E6 — the send-back texts, token-free: the normal `03a`, `03b`, `04` (hu, en) send back through
    `input-from-next.py add`, every item-writing sentence names the script; the training `03a`, `03b`, `04`
    have no send-back branch (no `input-from-next`, no `NX3`); the shared rule (hu, en) holds "everything at
    once", the threshold (an assumption) and the way out after the limit."""
    problems = []
    prompts = ROOT / "prompts"
    for lang in ("hu", "en"):
        for stem in ("03a-write-code-plan", "03b-write-test-plan", "04-write-tasks"):
            text = (prompts / f"skills-{lang}" / f"{stem}.md").read_text(encoding="utf-8")
            if "input-from-next.py add" not in text:
                problems.append(f"{lang}/{stem}: the script is not named")
            loose = re.findall(r"`(?:spec|plan)-input-from-next\.md` egy tételébe kerül(?! — az `input-from-next\.py add`)"
                               r"|into an item of `(?:spec|plan)-input-from-next\.md`(?! — written by `input-from-next\.py add`)",
                               text)
            if loose:
                problems.append(f"{lang}/{stem}: an item written without the script: {loose[0]!r}")
            train = (prompts / f"skills-{lang}" / "training" / f"{stem}.md").read_text(encoding="utf-8")
            for bad in ("input-from-next", "NX3", "NX5"):
                if bad in train:
                    problems.append(f"{lang}/training/{stem}: a send-back branch is left: `{bad}`")
        rule = (prompts / f"shared-{lang}" / "input-from-next.md").read_text(encoding="utf-8")
        needs = {"hu": ("Mindent egyszerre", "A küszöb", "feltevés", "nem próbálkozol újra",
                        "input-from-next.py add", "input-from-next.py close"),
                 "en": ("Everything at once", "The threshold", "assumption", "you do not retry",
                        "input-from-next.py add", "input-from-next.py close")}[lang]
        for need in needs:
            if need not in rule:
                problems.append(f"shared-{lang}/input-from-next.md: missing `{need}`")
    return done(ctx, problems)

def _03b_entry_gate_texts(ctx):
    """E11 — the `exit 1` branch of the entry gate of `03b` (normal and training, hu, en): the small gap is
    fixed in place (one approval in the normal skill, none in the training one), a substantive item is sent
    back through the script (normal) or decided as an assumption (training)."""
    problems = []
    needs = {("hu", False): ("**mind kis rés**", "**helyben javítod**", "**egy** jóváhagyásra", "**van köztük érdemi**",
                             "input-from-next.py add", "helyben javítva a `03b`-ben"),
             ("en", False): ("**all of them small gaps**", "**you fix them in place**", "on **one** approval",
                             "**a substantive one among them**", "input-from-next.py add", "fixed in place in `03b`"),
             ("hu", True): ("A **kis rést**", "helyben javítva a 03b-ben", "Az **érdemi** tételről", "feltevés:"),
             ("en", True): ("A **small gap**", "fixed in place in 03b", "On a **substantive** item", "assumption:")}
    for (lang, training), marks in needs.items():
        rel = f"skills-{lang}/" + ("training/" if training else "") + "03b-write-test-plan.md"
        text = (ROOT / "prompts" / rel).read_text(encoding="utf-8")
        m = re.search(r"^   - \*\*`1`\*\* →.*?(?=^   - \*\*`2`\*\*)", text, re.M | re.S)
        branch = m.group(0) if m else ""
        for mark in marks:
            if mark not in branch:
                problems.append(f"{rel}: the `exit 1` branch of the entry gate lacks `{mark}`")
        if training and "input-from-next" in branch:
            problems.append(f"{rel}: the training branch sends back")
    return done(ctx, problems)

# A kapu egy-egy ellenőrzése közvetlenül, a forrás nyelvi táblájával: a terv a kapu saját
# szakasz-neveiből épül (`sec`/`fld`), így nyelvtől független.
AG_PROBE = r"""
import importlib.util, json, sys
sys.path.insert(0, sys.argv[1])
spec = importlib.util.spec_from_file_location("agc", sys.argv[1] + "/analyze-gate-check.py")
agc = importlib.util.module_from_spec(spec); spec.loader.exec_module(agc)
from lang_keys import sec, fld
class F:
    def __init__(self): self.items = []
    def add(self, rule, phase, msg): self.items.append([rule, phase, msg])
    def suggest(self, *a): pass
    def note(self, *a): pass
cases = json.loads(sys.stdin.read())
out = []
for c in cases:
    text = c["plan"].format(**{k: sec(k) for k in c.get("secs", [])}, **{k: fld(k) for k in c.get("flds", [])})
    f = F()
    if c["check"] == "http":
        open("conv.md", "w", encoding="utf-8").write(c["conv"].format(https=fld("f_https_everywhere")))
        agc.check_http_everywhere("", text, "conv.md", f)
    elif c["check"] == "ev5":
        agc.check_target_environment(text, f)
    elif c["check"] == "bc1":
        import os
        open("conventions.md", "w", encoding="utf-8").write(c.get("conv", ""))
        for name, cfg in c.get("plugins", {}).items():
            os.makedirs(os.path.join(".alespec-plugins", name), exist_ok=True)
            open(os.path.join(".alespec-plugins", name, "config.json"), "w", encoding="utf-8").write(json.dumps(cfg))
        agc.check_build_consumers(text, "conventions.md", ".", f)
    elif c["check"] == "ti1":
        agc.check_test_ids(text, f)
    elif c["check"] == "tr":
        import os, pathlib
        for rel, body in c.get("files", {}).items():
            pth = pathlib.Path(rel)
            if body is None:
                pth.unlink(missing_ok=True)
                continue
            pth.parent.mkdir(parents=True, exist_ok=True)
            pth.write_text(body, encoding="utf-8")
        agc.check_test_reuse(text, pathlib.Path("."), f, pathlib.Path("conventions.md"))
        agc.check_spec_coverage_scenarios(text, f)
    elif c["check"] == "devtest_env":
        agc.check_dev_test_env(text, f)
    elif c["check"] == "s3_code":
        agc.check_reverse_coverage_ids(text, f)
    elif c["check"] == "p4":
        agc.check_plan_coverage(text, set(c["known"]), set(c["referenced"]), f)
    elif c["check"] == "deploy":
        open("conventions.md", "w", encoding="utf-8").write(c["conv"])
        for rel, body in c.get("files", {}).items():
            open(rel, "w", encoding="utf-8").write(body)
        agc.check_deploy_affected(text, "conventions.md", f)
        agc.check_dev_deploy_validation(text, "conventions.md", ".", f, code_only=c.get("code_only", False))
        if c.get("da23"):
            agc.check_deploy_trial_row(text, "conventions.md", f)
            agc.check_smoke_config(text, "conventions.md", ".", f)
    elif c["check"] == "ko1":
        agc.check_target_environment(text, f, code_only=True)
        if not c.get("code_only"):
            agc.check_no_running_env(text, f)
    elif c["check"] == "tls":
        open("conventions.md", "w", encoding="utf-8").write(c["conv"])
        agc.check_tls_connections(text, "conventions.md", f, plan_only=True)
    elif c["check"] == "tls_mark":
        open("conventions.md", "w", encoding="utf-8").write(c["conv"])
        sugg = []
        f.suggest = lambda rule, phase, msg: sugg.append([rule, phase, msg])
        agc.check_tls_connections(text, "conventions.md", f, plan_only=c.get("plan_only", False))
        f.items.extend([["s:" + r, p, m] for r, p, m in sugg])
    elif c["check"] == "ts5":
        agc.check_test_scenarios(c["spec"].format(dod=sec("definition_of_done")), text, f)
        agc.check_coverage_chain(c["spec"].format(dod=sec("definition_of_done")), text, "", set(), f, plan_only=True)
    elif c["check"] == "ph3":
        open("conventions.md", "w", encoding="utf-8").write(c["conv"])
        agc.check_dev_test_presence(text, "conventions.md", f)
        sugg = []
        f.suggest = lambda rule, phase, msg: sugg.append([rule, phase])
        agc.check_deployment_subsection(text, "conventions.md", f)
        f.items.extend([[r, p, ""] for r, p in sugg])
    out.append([[r, p] + ([m] if c.get("msg") else []) for r, p, m in f.items])
print(json.dumps(out))
"""


# ── a deploy és a TLS enyhítése (improve-list37): KO1 „nincs futó környezet”, HT2 üres cella, HT3 javaslat,
#    PH3 / EV12 csak `Ciklusvégi dev-teszt: igen` mellett ────────────────────────────────────────────────

L37_NO_ENV = "## {environment_coords}\n\nnincs futó környezet ebben a ciklusban\n\n"
L37_TLS = ("## {environment_coords}\n\n**Cél-környezet:** lokális\n\n### {plan_tls_connections}\n\n"
           "| Azonosító | Kliens | Cél (host:port) | Telepítéskori forrás |\n|---|---|---|---|\n"
           "| TLS-01 | app | api.local:8443 | |\n\nA cím: https://api.local:8443/v1\n")


def _l37_deploy_tls(ctx):
    table = "\n## {machine_run_table}\n\n" + DT_HEAD.replace("{", "{{").replace("}", "}}")
    secs = ["environment_coords", "machine_run_table", "plan_tls_connections"]
    ready = conventions(dev="ready").replace("**Deploy állapota:** `ready`\n", DT_READY)
    no_dt = ("## {environment_coords}\n\n**Cél-környezet:** lokális\n" + table
             + "| unit | gyors | — | `python3 -c pass` | — | junit | — | lokális | validate |\n")
    cases = [
        {"check": "ko1", "secs": secs, "code_only": True, "plan": L37_NO_ENV},
        {"check": "ko1", "secs": secs, "plan": L37_NO_ENV + table
         + "| unit | gyors | — | `python3 -c pass` | — | junit | — | lokális | validate |\n"},
        {"check": "ko1", "secs": secs, "plan": L37_NO_ENV + table
         + "| e2e | nehéz | — | `npx playwright test` | — | junit | — | remote (dev01) | validate |\n"},
        {"check": "ko1", "secs": secs, "code_only": True, "plan": "## {environment_coords}\n\nsemmi\n"},
        {"check": "tls", "secs": secs, "conv": conventions(https="igen"), "plan": L37_TLS},
        {"check": "ph3", "secs": secs, "conv": ready.replace("**Ciklusvégi dev-teszt:** igen", "**Ciklusvégi dev-teszt:** nem"),
         "plan": no_dt},
        {"check": "ph3", "secs": secs, "conv": ready, "plan": no_dt},
    ]
    r, out = _ag_probe(ctx, cases)
    problems = []
    if out is None:
        problems.append(f"a próba nem futott: {(r.stdout + r.stderr)[-400:]}")
        return done(ctx, problems)
    rules = [[x[0] for x in o] for o in out]
    if rules[0]:
        problems.append(f"a `nincs futó környezet` sor a 03a kapuján nem elég: {rules[0]}")
    if rules[1]:
        problems.append(f"a sor + lokális gépi tábla bukik: {rules[1]}")
    if "C6" not in rules[2]:
        problems.append(f"a sor + címmel futó gépi sor nem Must fix (C6): {rules[2]}")
    if "EV1" not in rules[3]:
        problems.append(f"a cél-környezet és a sor nélkül nincs EV1: {rules[3]}")
    if "HT2" in rules[4] or "HT3" in rules[4]:
        problems.append(f"a TLS-tábla üres cellája / hiányzó TS-párja Must fix (HT2 / HT3): {out[4]}")
    if rules[5]:
        problems.append(f"`Ciklusvégi dev-teszt: nem` mellett PH3 / EV12 jelez: {rules[5]}")
    if "PH3" not in rules[6] or "EV12" not in rules[6]:
        problems.append(f"`Ciklusvégi dev-teszt: igen` mellett nincs PH3 + EV12: {rules[6]}")
    return done(ctx, problems)


# ── a jelölések (improve-list37 negyedik rész): TLS „nem tesztelhető”, „cikluson kívül” DoD, EV10 üzenet,
#    a 03b helyben javított spec-je friss bélyeggel ──────────────────────────────────────────────────────────

L37_TLS_ROWS = ("## {environment_coords}\n\n**Cél-környezet:** lokális\n\n### {plan_tls_connections}\n\n"
                "| Azonosító | Kliens | Cél (host:port) | Helyben | Telepítéskori forrás |\n|---|---|---|---|---|\n"
                "| TLS-01 | app | api.local:8443 | {cell} | — |\n\nA cím: https://api.local:8443/v1\n")
L37_SPEC = ("# Spec\n\n## {dod}\n\n- [ ] **DoD-01** — a válasz 200\n"
            "- [ ] **DoD-02** — a CI zöld a fő ágon {mark}\n")


def _l37_marks(ctx):
    secs = ["environment_coords", "plan_tls_connections"]
    conv = conventions(https="igen")
    plan_ts = "# Terv\n\n## {plan_test_scenarios}\n\n### TS-01 — a válasz (DoD-01)\n\n**Mit tesztelünk:** a végpont kétszázat ad vissza a kérésre\n"
    cases = [
        {"check": "tls_mark", "secs": secs, "conv": conv, "plan_only": True, "msg": True,
         "plan": L37_TLS_ROWS.replace("{cell}", "— (nem tesztelhető: a platform saját komponense)")},
        {"check": "tls_mark", "secs": secs, "conv": conv, "plan_only": True, "msg": True,
         "plan": L37_TLS_ROWS.replace("{cell}", "— (nem tesztelhető: )")},
        {"check": "tls_mark", "secs": secs, "conv": conv, "msg": True, "plan": L37_TLS_ROWS.replace("{cell}", "—")},
        {"check": "tls_mark", "secs": secs, "conv": conv, "msg": True,
         "plan": L37_TLS_ROWS.replace("{cell}", "— (nem tesztelhető: a platform saját komponense)")},
        {"check": "ts5", "msg": True, "secs": ["plan_test_scenarios"],
         "spec": L37_SPEC.replace("{mark}", "[cikluson kívül: CI]"), "plan": plan_ts},
        {"check": "ts5", "msg": True, "secs": ["plan_test_scenarios"], "spec": L37_SPEC.replace("{mark}", ""), "plan": plan_ts},
    ]
    r, out = _ag_probe(ctx, cases)
    problems = []
    if out is None:
        return done(ctx, [f"a próba nem futott: {(r.stdout + r.stderr)[-400:]}"])
    rules = [[x[0] for x in o] for o in out]
    if any(x in ("HT2", "HT3", "s:HT3") for x in rules[0]):
        problems.append(f"a jelölt TLS-sor pár-javaslatot / hibát kap: {out[0]}")
    if "HT2" not in rules[1]:
        problems.append(f"az ok nélküli jelölés nem Must fix (HT2): {out[1]}")
    if "s:HT3" not in rules[2]:
        problems.append(f"a `--plan-code-only` mód a jelöletlen `—` cellára nem javasol: {out[2]}")
    if rules[3]:
        problems.append(f"a jelölt sor a `--plan-code-only` módban jelez: {out[3]}")
    dod2 = lambda o: [x for x in o if x[0] in ("TS5", "C1", "C3") and "DoD-02" in x[2]]
    if dod2(out[4]):
        problems.append(f"a „cikluson kívül” pont forgatókönyvet / lefedést kér: {dod2(out[4])}")
    if not any(x[0] == "TS5" for x in dod2(out[5])):
        problems.append(f"a jelöletlen DoD-02 TS5 nélkül átment: {out[5]}")
    # EV10: az üzenet megnevezi a kézi, helyi CLI-s kivételt
    keys = json.loads((SCRIPTS.parent / "lang" / "status-keys.json").read_text(encoding="utf-8"))
    ev10 = [v for grp in keys.values() for g in grp.values() if isinstance(g, dict) for k, v in g.items() if k == "ag_ev10"]
    if len(ev10) != 2 or not all("[local]" in v and "CHECK" in v for v in ev10):
        problems.append("az `ag_ev10` üzenete nem nevezi meg a kézi, helyi CLI-s `[local]` kivételt")
    # dod-check: a jelölt pont „cikluson kívül” sor, bizonyíték nélkül sem bukik
    c = "specs/cycle-01-x"
    spec = ("# Spec\n\n## Definition of done\n\n- [ ] **DoD-01** — a\n      · _bizonyíték:_ `manual: kézi ellenőrzés`\n"
            "- [ ] **DoD-02** — b [cikluson kívül: CI]\n")
    rd = f"{c}/test-report/validate/round-01"
    root = project(ctx, conventions(), files={f"{c}/spec.md": spec, f"{rd}/results.json": "{}"})
    r = script(ctx, "dod-check.py", c, "--round-dir", rd, cwd=root)
    line = next((ln for ln in ((r.stdout or "") + (r.stderr or "")).splitlines() if "DoD-02" in ln), "")
    if "cikluson kívül" not in line:
        problems.append(f"a dod-check nem írja ki a „cikluson kívül” sort: {line!r}")
    return done(ctx, problems)


# ── a gépi kapu gyakorló profilja: csak a megtartott szabályok; rendes telepítésben semmi nem változik ──────

TRAINING_PROBE = r"""
import importlib.util, json, sys
sys.path.insert(0, sys.argv[1])
spec = importlib.util.spec_from_file_location("agc", sys.argv[1] + "/analyze-gate-check.py")
agc = importlib.util.module_from_spec(spec); spec.loader.exec_module(agc)
from lang_keys import sec
plan = ("# Terv\n\n## " + sec("spec_coverage") + "\n\n| Spec | Terv |\n|---|---|\n\nGyakorló módban nincs használva.\n\n"
        "## " + sec("machine_run_table") + "\n\nsor\n")
out = []
for training in (False, True):
    f = agc.Findings()
    f.add("TS2", "03", "x"); f.add("C1", "03", "x"); f.add("P1", "03", "x"); f.add("PH1", "03", "x")
    f.add("S1", "03", "hiányzik a `" + sec("spec_coverage") + "` tábla")
    f.add("S1", "03", "hiányzik a `" + sec("machine_run_table") + "` tábla")
    f.suggest("HT3", "03", "x")
    agc.apply_training_profile(f, "", plan, "", training=training)
    out.append([[c for c, _p, _m in f.items], [c for c, _p, _m in f.suggestions]])
print(json.dumps(out))
"""


def _l37_training_profile(ctx):
    r = ctx.run([sys.executable, "-c", TRAINING_PROBE, str(SCRIPTS)], cwd=ctx.workdir, timeout=60)
    problems = []
    try:
        out = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return done(ctx, [f"a próba nem futott: {(r.stdout + r.stderr)[-400:]}"])
    normal, training = out
    if normal != [["TS2", "C1", "P1", "PH1", "S1", "S1"], ["HT3"]]:
        problems.append(f"rendes telepítésben a profil kiszűrt valamit: {normal}")
    if training != [["P1", "PH1", "S1"], []]:
        problems.append(f"gyakorló módban nem csak a megtartott szabályok maradtak (P1, PH1, a jelöletlen S1): {training}")
    if "gyakorló mód" not in r.stdout and "training mode" not in r.stdout:
        problems.append("a kimaradt tételek sora nem íródott ki")
    return done(ctx, problems)


# A gyakorló mintaciklus (`tests/t0-data/training-hu`: a `03b` utáni ciklus, a kimaradó szakaszok — fordított és
# spec-lefedettség, regressziós érintettség — „Gyakorló módban nincs használva.” jelöléssel): gyakorló telepítésben
# (a scriptek mellett `training_mode: true`) a kapu és a 2.9 olvasói elakadás nélkül mennek; rendes telepítésben a
# terv kapuja bukik. A `validate-gate-check` (a `tasks.md` kell hozzá) és a `manual-test-gate-check` (a kézi
# tesztterv nem a gyakorló folyamat része) nem ennek az állapotnak az olvasója.

TRAINING_READERS = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import doc_parsers as d
p = open(sys.argv[2] + "/plan.md", encoding="utf-8").read()
s = open(sys.argv[2] + "/spec.md", encoding="utf-8").read()
print(json.dumps({"ts": len(d.ts_scenarios(p)), "blocks": len(d.parse_ts_blocks(p)), "dod": len(d.dod_rows(s)),
                  "ti": len(d.plan_ti_refs(p)), "tls": len(d.tls_connections(p)),
                  "unused": sorted(d.training_unused_sections(p))}))
"""


def _l37_training_cycle(ctx):
    problems = []
    inst = ctx.workdir / "inst" / ".claude"
    shutil.copytree(SCRIPTS, inst / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    (inst / "lang").mkdir(parents=True)
    shutil.copy(SCRIPTS.parent / "lang" / "status-keys.json", inst / "lang" / "status-keys.json")
    (inst / "alespec-install.json").write_text('{"platform": "claude", "training_mode": true}', encoding="utf-8")
    tscripts = inst / "scripts"
    root = ctx.workdir / "proj"
    shutil.copytree(ROOT / "tests" / "t0-data" / "training-hu", root)
    (root / "docs").mkdir(exist_ok=True)
    (root / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
    git(root, "init", "-q", "-b", "feature/cycle-01-slugify")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 03b-test-plan")
    c = "specs/cycle-01-slugify"
    env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        env.pop(k, None)
    def run(name, *args):
        return ctx.run([sys.executable, str(tscripts / name), *args], cwd=root, env=env, stdin_devnull=True, timeout=300)
    for mode in ("--plan-code-only", "--plan-only"):
        r = run("analyze-gate-check.py", c, mode)
        expect(r, 0, problems=problems, label=f"gyakorló kapu {mode}")
    r = run("analyze-gate-check.py", c, "--plan-only")
    if "a kapu nem mér újra" not in (r.stdout or ""):
        problems.append("a gyakorló kapu a változatlan dokumentumokat újramérte (nincs lenyomat-sor)")
    (root / c / "analyze" / "gate-stamp.json").unlink(missing_ok=True)
    r = run("analyze-gate-check.py", c, "--plan-only")
    if "gyakorló mód:" not in (r.stdout or ""):
        problems.append("a gyakorló kapu nem írta ki a kimaradt tételek sorát")
    r = script(ctx, "analyze-gate-check.py", c, "--plan-only", cwd=root)
    expect(r, 1, "C1", problems=problems, label="ugyanez rendes telepítésben bukik")
    r = run("run-tests.py", f"{c}/plan.md", "--round-dir", f"{c}/test-report/implement/round-01",
            "--type", "gyors", "--phase", "implement")
    expect(r, 0, "VERDICT: PASS", problems=problems, label="run-tests (a gépi tábla megmaradt)")
    for name, args in (("test-substance-check.py", (c, "--repo-root", ".")), ("drift-check.py", (c,)),
                       ("cycle-status.py", (c,)),
                       ("ds22-gate-check.py", ("docs", "--spec-file", f"{c}/spec.md", "--plan-file", f"{c}/plan.md"))):
        r = run(name, *args)
        expect(r, 0, problems=problems, label=name)
        if "Traceback" in (r.stdout or "") + (r.stderr or ""):
            problems.append(f"{name}: kivétel a jelölt szakaszokon")
    r = ctx.run([sys.executable, "-c", TRAINING_READERS, str(tscripts), str(root / c)], cwd=root, timeout=60)
    try:
        got = json.loads(r.stdout)
    except ValueError:
        return done(ctx, problems + [f"a közös olvasó elakadt: {(r.stdout + r.stderr)[-300:]}"])
    if got["ts"] < 1 or got["blocks"] < 1 or got["dod"] < 1:
        problems.append(f"a megtartott szakaszok olvasása üres: {got}")
    if len(got["unused"]) != 3:
        problems.append(f"a jelölt szakaszok felismerése: {got['unused']}")
    return done(ctx, problems)


def _ag_probe(ctx, cases):
    r = ctx.run([sys.executable, "-c", AG_PROBE, str(SCRIPTS)], cwd=ctx.workdir,
                input=json.dumps(cases), timeout=60)
    try:
        return r, json.loads(r.stdout)
    except ValueError:
        return r, None


# ── DA1 a feltétel-táblából, DA4 — a dev deploy a validálásban ───────────────

DA_SECS = ["environment_coords", "plan_deployment", "machine_run_table"]
DA_FLDS = ["f_deploy_affected", "f_deploy_trial", "f_dev_deploy_validate", "f_dev_config"]
DA_KF = ("\n## Konfiguráció\n\n| Paraméter | Honnan jön (default / fájl / env) | Lokális futás | Unit/integrációs teszt "
         "| Konténer / compose | Dev deploy | Ha hiányzik | Hatás | Igazoló teszt |\n|---|---|---|---|---|---|---|---|---|\n"
         "| `payment.timeout` | env `PAYMENT_TIMEOUT` | 5s | 5s | 5s | — | 5s | időkorlát | `test_timeout` |\n")
DA_TABLE = ("\n## {machine_run_table}\n\n" + DT_HEAD.replace("{", "{{").replace("}", "}}")
            + "| unit | gyors | — | `python3 -c pass` | — | junit | — | lokális | validate |\n")
DA_DEVTEST = "| e2e-dev | nehéz | — | `python3 -c pass` | — | junit | — | remote (dev01) | dev-test |\n"


def _da_plan(affected="igen — új környezeti változó (`PAYMENT_TIMEOUT`)", dev=None, devconf=None, paths="`src/app.py`",
             devtest=True, trial="igen — kipróbáljuk"):
    head = "## {environment_coords}\n\n### {plan_deployment}\n\n**{f_deploy_affected}:** " + affected + "\n"
    if trial is not None:
        head += "**{f_deploy_trial}:** " + trial + "\n"
    if dev is not None:
        head += "**{f_dev_deploy_validate}:** " + dev + "\n"
    if devconf is not None:
        head += "**{f_dev_config}:** " + devconf + "\n"
    return (head + "\n### [P-01] A fizetés időkorlátja\n\n- " + paths + "\n" + DA_KF + DA_TABLE
            + (DA_DEVTEST if devtest else ""))


def _da_conv(rows="| `files` | `deploy/**` | a telepítő készlet |\n| `config` | `deploy-source` | x |\n",
             devval="`yes`", route="`all`", pr="no", ready=True):
    conv = conventions(pr=pr, devval=devval, route=route, dev="ready" if ready else "needed")
    if ready:
        conv = conv.replace("**Deploy állapota:** `ready`\n", DT_READY)
    conv = conv.replace(COND_FILES_ROW + "| `config` | `deploy-source` | telepítéskor beadott paraméter |\n", rows)
    return conv


def _da_case(conv, plan, code_only=False, msg=False, files=None, da23=False):
    return {"check": "deploy", "conv": conv, "secs": DA_SECS, "flds": DA_FLDS, "plan": plan,
            "code_only": code_only, "msg": msg, "files": files or {}, "da23": da23}


def _ag_deploy_conditions_files(ctx):
    """A `DA1` a feltétel-tábla `files` soraiból: a `deploy/**` mintára eső tervezett fájl mellett a
    `Telepítést érint: nem` `Must fix`, a lelet a mintát és a táblát nevezi (ugyanaz a jel, mint a
    korábbi `Telepítési fájlok` mezőből); `files` sor nélkül (csak `config`) nincs lelet."""
    no = "nem — csak kód"
    conv_files = _da_conv(devval="`no — kézzel`", route="—")
    conv_nofiles = _da_conv(rows="| `config` | `deploy-source` | x |\n", devval="`no — kézzel`", route="—")
    plan_deploy = _da_plan(affected=no, paths="`deploy/values.yaml`")
    cases = [_da_case(conv_files, plan_deploy, msg=True),
             _da_case(conv_nofiles, plan_deploy)]
    r, got = _ag_probe(ctx, cases)
    problems = []
    if r.returncode != 0 or got is None:
        problems.append(f"rc={r.returncode} — {(r.stderr or '').strip()[-300:]}")
        return done(ctx, problems)
    da1 = [[x for x in g if x[0] == "DA1"] for g in got]
    if len(da1[0]) != 1 or "deploy/values.yaml" not in da1[0][0][2] or "Telepítést érintő változások" not in da1[0][0][2]:
        problems.append(f"files-jel: {da1[0]}")
    if da1[1]:
        problems.append(f"files sor nélkül nem lehet lelet: {da1[1]}")
    return done(ctx, problems)


def _ag_deploy_conditions_config_deploy_source(ctx):
    """`config: deploy-source` (a sablon alapsora, a korábbi viselkedés): a KF1 `Dev deploy` cellája
    telepítéskor beadott forrást nevez → `DA1` a `nem`-re, a lelet a feltételt nevezi; a sor nélkül
    (csak `files`) ugyanez a terv nem jelez."""
    no = "nem — csak kód"
    kf_src = DA_KF.replace("| — | 5s | időkorlát", "| `values.yaml` env | 5s | időkorlát")
    plan = _da_plan(affected=no).replace(DA_KF, kf_src)
    src = _da_conv(rows="| `config` | `deploy-source` | x |\n", devval="`no — kézzel`", route="—")
    files_only = _da_conv(rows="| `files` | `deploy/**` | x |\n", devval="`no — kézzel`", route="—")
    r, got = _ag_probe(ctx, [_da_case(src, plan, msg=True), _da_case(files_only, plan)])
    problems = []
    if r.returncode != 0 or got is None:
        return done(ctx, [f"rc={r.returncode} — {(r.stderr or '').strip()[-300:]}"])
    da1 = [[x for x in g if x[0] == "DA1"] for g in got]
    if len(da1[0]) != 1 or "config: deploy-source" not in da1[0][0][2]:
        problems.append(f"deploy-source jel: {da1[0]}")
    if da1[1]:
        problems.append(f"deploy-source sor nélkül nem lehet lelet: {da1[1]}")
    return done(ctx, problems)


def _ag_deploy_conditions_config_env(ctx):
    """`config: env`: a KF1 `Honnan jön` cellája környezeti változót nevez → `DA1` a `nem`-re;
    `env` sor nélkül (csak `deploy-source`, a cella nem telepítéskori forrás) nincs jel;
    `config: any` bármely KF1-sorra jelez."""
    no = "nem — csak kód"
    env = _da_conv(rows="| `config` | `env` | x |\n", devval="`no — kézzel`", route="—")
    src = _da_conv(rows="| `config` | `deploy-source` | x |\n", devval="`no — kézzel`", route="—")
    any_ = _da_conv(rows="| `config` | `any` | x |\n", devval="`no — kézzel`", route="—")
    plan = _da_plan(affected=no)
    r, got = _ag_probe(ctx, [_da_case(env, plan, msg=True), _da_case(src, plan), _da_case(any_, plan, msg=True)])
    problems = []
    if r.returncode != 0 or got is None:
        return done(ctx, [f"rc={r.returncode} — {(r.stderr or '').strip()[-300:]}"])
    da1 = [[x for x in g if x[0] == "DA1"] for g in got]
    if len(da1[0]) != 1 or "config: env" not in da1[0][0][2]:
        problems.append(f"env: {da1[0]}")
    if da1[1]:
        problems.append(f"deploy-source, env cella: {da1[1]}")
    if len(da1[2]) != 1 or "config: any" not in da1[2][0][2]:
        problems.append(f"any: {da1[2]}")
    return done(ctx, problems)


def _da4(got):
    return sorted([x[0], x[1]] for x in got if x[0] == "DA4")


def _ag_da4_missing_field(ctx):
    """`DA4`: `yes` + `all` + `ready` deploy + `Telepítést érint: igen` mellett a terv mezője
    hiányzik → `DA4` a `03`-ra; a `nem` is; indok nélküli `igen` is; a teljes terv zöld."""
    conv = _da_conv(rows="| `config` | `env` | x |\n")
    ok_conf = "`deploy/values-dev.yaml` — `payment.timeout`"
    cases = [_da_case(conv, _da_plan(devconf=ok_conf)),
             _da_case(conv, _da_plan(dev="nem — nem kell", devconf=ok_conf)),
             _da_case(conv, _da_plan(dev="igen", devconf=ok_conf)),
             _da_case(conv, _da_plan(dev="igen — `config: env` (`PAYMENT_TIMEOUT`)", devconf=ok_conf))]
    r, got = _ag_probe(ctx, cases)
    want = [[["DA4", "03"]], [["DA4", "03"]], [["DA4", "03"]], []]
    if r.returncode != 0 or got is None or [_da4(g) for g in got] != want:
        return done(ctx, [f"DA4 mező: rc={r.returncode} {got and [_da4(g) for g in got]} (várt {want}) — "
                          f"{(r.stderr or '').strip()[-300:]}"])
    return done(ctx, [])


def _ag_da4_no_dev_test_row(ctx):
    """`DA4` a teszt-félben: `dev-test` fázisú sor nélkül `03b`; a kód-fél (`code_only`) módjában
    nem mér; a projekt-tábla öröklött `dev-test` sora is elég."""
    conv = _da_conv(rows="| `config` | `env` | x |\n")
    plan = _da_plan(dev="igen — `config: env`", devconf="`deploy/values-dev.yaml` — `payment.timeout`", devtest=False)
    inherited = conv.replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD
                             + DA_DEVTEST + "\n")
    r, got = _ag_probe(ctx, [_da_case(conv, plan), _da_case(conv, plan, code_only=True), _da_case(inherited, plan)])
    want = [[["DA4", "03b"]], [], []]
    if r.returncode != 0 or got is None or [_da4(g) for g in got] != want:
        return done(ctx, [f"DA4 dev-test: rc={r.returncode} {got and [_da4(g) for g in got]} (várt {want}) — "
                          f"{(r.stderr or '').strip()[-300:]}"])
    return done(ctx, [])


def _ag_da4_dev_config_coverage(ctx):
    """`DA4` a `Dev-konfiguráció` mezőn: hiányzik → `03`; a kiváltó KF1-sor paramétere nincs a
    listán → `03`; a hely a repó fájlja, és a kulcs nincs benne → `03`; a fájlban `PAYMENT_TIMEOUT`
    env-alakban → zöld; ConfigMap-név (nem fájl) → csak a lista számít."""
    conv = _da_conv(rows="| `config` | `env` | x |\n")
    dev = "igen — `config: env`"
    cases = [_da_case(conv, _da_plan(dev=dev)),
             _da_case(conv, _da_plan(dev=dev, devconf="`deploy/values-dev.yaml` — `other.key`")),
             _da_case(conv, _da_plan(dev=dev, devconf="`values-dev.yaml` — `payment.timeout`"),
                      files={"values-dev.yaml": "other: 1\n"}),
             _da_case(conv, _da_plan(dev=dev, devconf="`values-dev.yaml` — `payment.timeout`"),
                      files={"values-dev.yaml": "env:\n  PAYMENT_TIMEOUT: 5s\n"}),
             _da_case(conv, _da_plan(dev=dev, devconf="`payment-config` (ConfigMap) — `payment.timeout`"))]
    r, got = _ag_probe(ctx, cases)
    want = [[["DA4", "03"]], [["DA4", "03"]], [["DA4", "03"]], [], []]
    if r.returncode != 0 or got is None or [_da4(g) for g in got] != want:
        return done(ctx, [f"DA4 Dev-konfiguráció: rc={r.returncode} {got and [_da4(g) for g in got]} (várt {want}) — "
                          f"{(r.stderr or '').strip()[-300:]}"])
    return done(ctx, [])


def _ag_da4_route_no_pr(ctx):
    """`DA4` és az útvonal: `PR submission: yes` + `no-pr` → nem él; `yes` + `all` → él;
    `PR submission: no` + `no-pr` → él; a projekt `no — <indok>` → nem él."""
    plan = _da_plan(devconf="`deploy/values-dev.yaml` — `payment.timeout`")
    rows = "| `config` | `env` | x |\n"
    cases = [_da_case(_da_conv(rows=rows, route="`no-pr`", pr="yes"), plan),
             _da_case(_da_conv(rows=rows, route="`all`", pr="yes"), plan),
             _da_case(_da_conv(rows=rows, route="`no-pr`", pr="no"), plan),
             _da_case(_da_conv(rows=rows, devval="`no — kézzel teszteljük`", route="—"), plan)]
    r, got = _ag_probe(ctx, cases)
    want = [[], [["DA4", "03"]], [["DA4", "03"]], []]
    if r.returncode != 0 or got is None or [_da4(g) for g in got] != want:
        return done(ctx, [f"DA4 útvonal: rc={r.returncode} {got and [_da4(g) for g in got]} (várt {want}) — "
                          f"{(r.stderr or '').strip()[-300:]}"])
    return done(ctx, [])


def _ag_da4_deploy_not_ready(ctx):
    """`DA4` nem `ready` deploy mellett nem él (a validálás kimondja a kihagyást)."""
    conv = _da_conv(rows="| `config` | `env` | x |\n", ready=False)
    r, got = _ag_probe(ctx, [_da_case(conv, _da_plan())])
    if r.returncode != 0 or got is None or _da4(got[0]):
        return done(ctx, [f"DA4 nem ready: rc={r.returncode} {got} — {(r.stderr or '').strip()[-300:]}"])
    return done(ctx, [])


# ── R1 / MG8 — a projekten kívüli fájl útvonala ─────────────────────────────

def _rp1_outside_cases(base, root):
    """A négy pont dokumentuma: (ciklus, szöveg, várt-e lelet, a kimenetben várt szó)."""
    sib = base / "sib"
    rel_doc = "[a](../../docs/a.md)"
    return [
        ("cycle-01-a",
         f"# Spec\n\nA konfig: {sib}/x.conf, és `{sib}/y.conf`; a másik gépen "
         "`/home/dev/repositories/acme/config-repo/nginx.conf`.\n\n"
         f"```bash\ngit -C {sib} diff\n```\n", False, None),
        ("cycle-02-b",
         "# Spec\n\nA konfig: `../../sib/x.conf`.\n\n```bash\ngit -C ../../sib diff\n```\n",
         True, str(sib)),
        ("cycle-03-c", f"# Spec\n\nA kód: `{root}/src/app.ts`.\n", True, None),
        ("cycle-04-d", f"# Spec\n\nLásd: {rel_doc}.\n", False, None),
    ]


def _rp1_outside_tree(ctx):
    base = ctx.workdir / "w"
    root = base / "y" / "repo"
    (base / "sib").mkdir(parents=True)
    (base / "sib" / "x.conf").write_text("x\n", encoding="utf-8")
    (root / "src").mkdir(parents=True)
    (root / "src" / "app.ts").write_text("x\n", encoding="utf-8")
    (root / "docs").mkdir()
    (root / "docs" / "a.md").write_text("# a\n", encoding="utf-8")
    return base, root


def _ag_r1_outside_repo(ctx):
    """`R1`: a repón kívüli abszolút útvonal nem hiba; a repó gyökeréből kifelé mutató `../`
    (backtickben, kódblokkban) hiba, a gyökérből feloldott abszolút alakkal; a repó gyökerének
    abszolút alakja hiba marad; a repón belülre oldódó fájl-relatív dokumentum-link nem `R1`."""
    base, root = _rp1_outside_tree(ctx)
    problems = []
    for cycle, text, bad, needle in _rp1_outside_cases(base, root):
        (root / "specs" / cycle).mkdir(parents=True)
        (root / "specs" / cycle / "spec.md").write_text(text, encoding="utf-8")
        r = script(ctx, "analyze-gate-check.py", f"specs/{cycle}", "--paths-only", cwd=root)
        out = (r.stdout or "") + (r.stderr or "")
        has = "[R1]" in out
        if has != bad or (bad and r.returncode != 1) or (not bad and r.returncode != 0):
            problems.append(f"{cycle}: rc={r.returncode}, R1={has} (várt {bad}) — {out.strip()[-300:]}")
        elif needle and needle not in out:
            problems.append(f"{cycle}: a kimenetben nincs a feloldott abszolút alak ({needle}) — {out.strip()[-300:]}")
    return done(ctx, problems)


def _mtg_mg8_outside_repo(ctx):
    """`MG8`: ugyanaz a négy pont a `manual-test-plan.md`-ben, mint az `R1`-nél."""
    base, root = _rp1_outside_tree(ctx)
    problems = []
    head = "# Manuális tesztterv\n\n**Státusz:** Tervezett\n\n"
    for cycle, text, bad, needle in _rp1_outside_cases(base, root):
        (root / "specs" / cycle).mkdir(parents=True)
        (root / "specs" / cycle / "manual-test-plan.md").write_text(head + text.split("\n", 2)[2],
                                                                     encoding="utf-8")
        r = script(ctx, "manual-test-gate-check.py", f"specs/{cycle}", cwd=root)
        out = (r.stdout or "") + (r.stderr or "")
        has = "[MG8]" in out
        if has != bad:
            problems.append(f"{cycle}: MG8={has} (várt {bad}) — {out.strip()[-300:]}")
        elif needle and needle not in out:
            problems.append(f"{cycle}: a kimenetben nincs a feloldott abszolút alak ({needle}) — {out.strip()[-300:]}")
    return done(ctx, problems)


def _mtg_mg11_ts_refs(ctx):
    """`MG11`: a csoport-fejléc `TS-NN` hivatkozása létezik a `plan.md`-ben — az ismeretlen `TS-07`
    lelet, a létező `TS-01` nem; `plan.md` nélkül (quick-flow) nincs `MG11` lelet."""
    root = ctx.workdir / "mg11"
    problems = []
    plan = "# Terv\n\n#### TS-01 [local] — Első  (DoD-01)\n\nx\n"
    doc = ("# Manuális tesztterv\n\n**Státusz:** Tervezett\n\n## 4. Kézi tesztcsoportok\n\n"
           "### TG-01 — Egy  (DoD-01 · TS-01)\n\nx\n\n### TG-02 — Kettő  (DoD-01 · TS-07)\n\nx\n")
    for cycle, with_plan in (("cycle-01-a", True), ("cycle-02-b", False)):
        d = root / "specs" / cycle
        d.mkdir(parents=True)
        (d / "manual-test-plan.md").write_text(doc, encoding="utf-8")
        if with_plan:
            (d / "plan.md").write_text(plan, encoding="utf-8")
        r = script(ctx, "manual-test-gate-check.py", f"specs/{cycle}", cwd=root)
        out = (r.stdout or "") + (r.stderr or "")
        hits = [l for l in out.splitlines() if "[MG11]" in l]
        if with_plan and (len(hits) != 1 or "TS-07" not in hits[0] or "TG-02" not in hits[0]):
            problems.append(f"{cycle}: az MG11 lelet: {hits} — {out.strip()[-300:]}")
        if not with_plan and hits:
            problems.append(f"{cycle}: plan.md nélkül MG11 lelet: {hits}")
    return done(ctx, problems)

def _mtg_mg12_ti_refs(ctx):
    """`MG12`: a csoport-fejléc leltár-hivatkozása (`TI-…`) létező, nem kivezetett tétel — a létező
    `TI-U-0001` nem lelet, a kivezetett `TI-U-0002` és a nem létező `TI-U-0009` igen."""
    root = ctx.workdir / "mg12"
    problems = []
    for rel, body in TR_FILES.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(body, encoding="utf-8")
    doc = ("# Manuális tesztterv\n\n**Státusz:** Tervezett\n\n## 4. Kézi tesztcsoportok\n\n"
           "### TG-01 — Egy  (DoD-01 · TI-U-0001)\n\nx\n\n### TG-02 — Kettő  (DoD-01 · TI-U-0002, TI-U-0009)\n\nx\n")
    d = root / "specs" / "cycle-01-a"
    d.mkdir(parents=True)
    (d / "manual-test-plan.md").write_text(doc, encoding="utf-8")
    r = script(ctx, "manual-test-gate-check.py", "specs/cycle-01-a", cwd=root)
    out = (r.stdout or "") + (r.stderr or "")
    hits = [l for l in out.splitlines() if "[MG12]" in l]
    if len(hits) != 2 or not any("TI-U-0002" in h for h in hits) or not any("TI-U-0009" in h for h in hits) \
            or any("TI-U-0001" in h for h in hits):
        problems.append(f"az MG12 leletek: {hits} — {out.strip()[-400:]}")
    return done(ctx, problems)


HT_CONV = "# K\n\n- **{https}:** igen\n"
HT_SECS = ["environment_coords", "plan_http_exceptions", "plan_http_exceptions_test", "testing_strategy",
           "e2e_infrastructure", "test_specification", "unit_tests"]
HT_CODE = "## {environment_coords}\n\n- API: http://api.dev01.example:8080/v1\n"
HT_CODE_LIST = "\n#### {plan_http_exceptions}\n\n- `api.dev01.example:8080` — a dev01 belső, TLS nélküli API\n"
HT_TEST = ("\n## {testing_strategy}\n\n### {e2e_infrastructure}\n\nA mock: `curl http://localhost:8089/health`\n")
HT_TEST_LIST = "\n#### {plan_http_exceptions_test}\n\n- `localhost:8089` — a mock-szerver TLS nélkül fut\n"
HT_TAIL = "\n## {test_specification}\n\n### {unit_tests}\n\nx\n"


def _ag_https_test_list(ctx):
    """`HT1` a két kivétel-listával: a teszt-szakasz címe a teszt-listán nem találat; nélküle
    `célfázis 03b`; a kód-félbeli cím a kód-lista nélkül `03`; a teszt-lista nélküli régi
    terv a mai eredményt adja; ha csak a teszt-lista áll, a kód-félbeli cím `03` marad (a
    két cím részszöveg-ütközése nem téveszti össze a listákat)."""
    def case(plan):
        return {"check": "http", "conv": HT_CONV, "secs": HT_SECS, "plan": plan}
    cases = [case(HT_CODE + HT_CODE_LIST + HT_TEST + HT_TEST_LIST + HT_TAIL),   # (a)
             case(HT_CODE + HT_CODE_LIST + HT_TEST + HT_TAIL),                  # (b)
             case(HT_CODE + HT_TEST + HT_TEST_LIST + HT_TAIL),                  # (c), (e)
             case(HT_CODE + HT_TEST + HT_TAIL)]                                 # (d)
    r, got = _ag_probe(ctx, cases)
    want = [[], [["HT1", "03b"]], [["HT1", "03"]], [["HT1", "03"], ["HT1", "03b"]]]
    problems = []
    if r.returncode != 0 or got is None or [sorted(g) for g in got] != [sorted(w) for w in want]:
        problems.append(f"HT1: rc={r.returncode} {got} (várt: {want}) — {(r.stderr or '').strip()[-300:]}")
    return done(ctx, problems)


SRC_PLAN = ("## {environment_coords}\n\n**Cél-környezet:** lokális\n\n- API: {api}\n\n"
            "### {plan_code_sources}\n\n- tervezési szabály: a REST irányelv — https://wiki.example.org/rest-guide\n"
            "- https://docs.example.org/security\n\n"
            "## {testing_strategy}\n\n### {plan_test_sources}\n\n- tesztírási szabály: a Playwright útmutató — "
            "https://playwright.dev/docs/intro\n\n"
            "## {risks}\n\n- egy hivatkozás: a kiadási folyamat — https://wiki.example.org/release\n")


def _ag_tls_sources(ctx):
    """E29 — `#21`: with `HTTPS everywhere: no` a plan whose every `https://` stands in the `Sources — …` subsections
    (or in a reference line `- <instance>: <title> — <URL>` elsewhere) needs no TLS table (`--plan-only`: no `HT2`);
    the same plan with a real `https://<service>:<port>` address in the coordinates gets `HT2`; with `HTTPS
    everywhere: yes` the table stays mandatory, but the source links are not targets (`HT1` does not see them, and
    with a table listing only the real target there is no missing-target `HT2`)."""
    secs = ["environment_coords", "plan_code_sources", "testing_strategy", "plan_test_sources", "risks",
            "plan_tls_connections"]
    table = ("\n### {plan_tls_connections}\n\n| Azonosító | Kliens | Cél (host:port) | Telepítéskori forrás |\n"
             "|---|---|---|---|\n| TLS-01 | app | api.local:8443 | — |\n")
    cases = [
        {"check": "tls", "secs": secs, "conv": conventions(), "plan": SRC_PLAN.replace("{api}", "a helyi szolgáltatás")},
        {"check": "tls", "secs": secs, "conv": conventions(), "plan": SRC_PLAN.replace("{api}", "https://api.local:8443/v1")},
        {"check": "tls", "secs": secs, "conv": conventions(https="igen"), "plan": SRC_PLAN.replace("{api}", "x")},
        {"check": "tls", "secs": secs, "conv": conventions(https="igen"),
         "plan": SRC_PLAN.replace("{api}", "https://api.local:8443/v1") + table},
        {"check": "http", "secs": secs, "conv": HT_CONV,
         "plan": SRC_PLAN.replace("{api}", "x").replace("https://", "http://")},
    ]
    r, got = _ag_probe(ctx, cases)
    problems = []
    rules = [sorted({x[0] for x in g}) for g in got] if got is not None else None
    want = [[], ["HT2"], ["HT2"], [], []]
    if r.returncode != 0 or rules is None or [[x for x in g if x in ("HT1", "HT2")] for g in rules] != want:
        problems.append(f"#21: rc={r.returncode} {got} (want {want}) — {(r.stderr or '').strip()[-300:]}")
    return done(ctx, problems)

BC_PLAN = ("# Terv\n\n**{f_builds_build}:** {builds}\n\n## {planned_changes}\n\n### [P-BUILD] A Maven build\n\n"
           "- `pom.xml`: a fordítás és a tesztek{extra}\n\n## {new_dependencies}\n\n- `junit-jupiter` 5.10\n")
BC_INVENTORY = ("\n\n**{f_build_consumers}:**\n\n- `mvn -B -ntp spotless:check` — a `spotless-maven-plugin` 2.43 "
                "(`[P-BUILD]`)\n- `mvn -B test` — a `maven-surefire-plugin`")
BC_SPOTLESS = {"plugin": "command", "enabled": True, "run": [{"point": "implement_check", "priority": 10}],
               "plugin_settings": {"cmd": "mvn -B -ntp spotless:check", "teardown_cmd": "mvn -B clean:clean"}}


def _ag_build_consumers(ctx):
    """E30 — `#22`: in a cycle that builds the build system, with an instance bound to `implement_check` running
    `mvn -B -ntp spotless:check`, a build section without `spotless` gets `BC1` (target phase `03`) — and without the
    inventory a second one; with `spotless` in the inventory it is green; a cycle that does not build (no header)
    gets nothing; a disabled instance and the teardown command are not consumers; `BC1` blocks in a training
    install too (`TRAINING_BLOCKING`); the reverse direction stands in `GC1` and the `03b` reads the instances."""
    secs = ["planned_changes", "new_dependencies"]
    flds = ["f_builds_build", "f_build_consumers"]

    def case(builds="igen", extra="", plugins=None):
        return {"check": "bc1", "secs": secs, "flds": flds, "plugins": {"01-spotless": BC_SPOTLESS} if plugins is None else plugins,
                "plan": BC_PLAN.replace("{builds}", builds).replace("{extra}", extra)}
    off = dict(BC_SPOTLESS, enabled=False)
    cases = [case(), case(extra=BC_INVENTORY), case(builds="nem"), case(plugins={"01-spotless": off}),
             case(extra=BC_INVENTORY.replace("spotless", "formatter"))]
    r, got = _ag_probe(ctx, cases)
    want = [[["BC1", "03"], ["BC1", "03"]], [], [], [["BC1", "03"]], [["BC1", "03"]]]
    problems = []
    if r.returncode != 0 or got is None or [sorted(g) for g in got] != want:
        problems.append(f"BC1: rc={r.returncode} {got} (want {want}) — {(r.stderr or '').strip()[-300:]}")
    agc = (SCRIPTS / "analyze-gate-check.py").read_text(encoding="utf-8")
    block = re.search(r"TRAINING_BLOCKING = frozenset\(\{(.*?)\}\)", agc, re.S)
    if not block or '"BC1"' not in block.group(1):
        problems.append("BC1 is not in TRAINING_BLOCKING")
    for lang_, gc1, reads in (("hu", "fordított irány", ".alespec-plugins/*/config.json"),
                              ("en", "reverse direction", ".alespec-plugins/*/config.json")):
        if gc1 not in (ROOT / "prompts" / f"shared-{lang_}" / "quality-check-plan-code.md").read_text(encoding="utf-8"):
            problems.append(f"shared-{lang_}/quality-check-plan-code.md: GC1 without the reverse direction")
        if reads not in (ROOT / "prompts" / f"skills-{lang_}" / "03b-write-test-plan.md").read_text(encoding="utf-8"):
            problems.append(f"skills-{lang_}/03b-write-test-plan.md: does not read {reads}")
        if "f_build_consumers" not in (ROOT / "prompts" / f"skills-{lang_}" / "03a-write-code-plan.md").read_text(encoding="utf-8"):
            problems.append(f"skills-{lang_}/03a-write-code-plan.md: no build consumer inventory")
    return done(ctx, problems)

def _ag_plan_categories(ctx):
    """E31 — `#20`: `--plan-categories` gives `KT2` for a category outside the dictionary, with a ready request-file
    proposal (the next free `conventions-NN.md`, the exact `/as-project-setup` command); `EV5` for a planned remote
    category whose command in `conventions.md` points to a local host, naming the way out; a well-formed, known
    plan is green; a malformed value is `exit 2`; in the `03b` text (hu, en) the dry run stands before the first
    question; `cycle-status` writes `GATE GREEN` for an open `03b` whose gate is green."""
    problems = []
    root, c = _nx_state(ctx)
    conv = root / "conventions.md"
    text = conv.read_text(encoding="utf-8")
    text = text.replace("**Teszt-kategóriák:** unit", "**Teszt-kategóriák:** unit, e2e")
    text = text.replace("| exit | — | lokális | — | — |\n",
                        "| exit | — | lokális | — | — |\n| e2e | lassú | — | `curl -sf http://localhost:8080/health` | — | exit "
                        "| — | dev01 | — | — |\n", 1)
    conv.write_text(text, encoding="utf-8")
    (root / ".alespec-requests").mkdir()
    (root / ".alespec-requests" / "conventions-01.md").write_text("# régi kérés\n", encoding="utf-8")
    r = script(ctx, "analyze-gate-check.py", "--plan-categories", "unit:local,api:remote", c, cwd=root)
    expect(r, 1, "[KT2]", "`api`", ".alespec-requests/conventions-02.md", "/as-project-setup kérés:", problems=problems,
           label="KT2")
    r = script(ctx, "analyze-gate-check.py", "--plan-categories", "e2e:remote", c, cwd=root)
    expect(r, 1, "[EV5]", "localhost", "e2e-remote", problems=problems, label="EV5")
    if "conventions-0" in (r.stdout or ""):
        problems.append("EV5 alone printed a request proposal")
    r = script(ctx, "analyze-gate-check.py", "--plan-categories", "unit:local", c, cwd=root)
    expect(r, 0, "unit:local", problems=problems, label="green")
    r = script(ctx, "analyze-gate-check.py", "--plan-categories", "unit", c, cwd=root)
    expect(r, 2, problems=problems, label="usage")
    for lang_, first in (("hu", "> **🔴 KÖTELEZŐ ELSŐ KÉRDÉS"), ("en", "> **🔴 THE MANDATORY FIRST QUESTION")):
        body = (ROOT / "prompts" / f"skills-{lang_}" / "03b-write-test-plan.md").read_text(encoding="utf-8")
        if not (0 <= body.find("--plan-categories") < body.find(first)):
            problems.append(f"skills-{lang_}/03b-write-test-plan.md: the dry run is not before the first question")
    keys = json.loads((ROOT / "prompts" / "lang" / "status-keys.json").read_text(encoding="utf-8"))["hu"]
    plan = root / c / "plan.md"
    plan.write_text(plan.read_text(encoding="utf-8").replace(
        f"`{keys['status']['ready_for_tasks']}`", f"`{keys['status']['ready_for_test_plan']}`", 1), encoding="utf-8")
    r = script(ctx, "cycle-status.py", c, cwd=root)
    expect(r, 0, keys["ui"]["s_gate_green"], "/as-write-test-plan cycle-01-slugify", problems=problems,
           label="cycle-status")
    return done(ctx, problems)

def _cs_branch_aware(ctx):
    """E32 — `#16`: in a git repository the cycle lives on a `feature/` branch, on the main branch its folder holds
    only an ignored remnant → `cycle-status` warns and names the branch, without "NOT YET RUN"; the list without a
    cycle shows the branch; on the cycle's branch the output has no warning; `main-ahead-check.py` on the main
    branch lists the open cycle branches for the status call; the `as-cycle-status` text (hu, en) checks the branch
    before interpreting the output."""
    problems = []
    keys = json.loads((ROOT / "prompts" / "lang" / "status-keys.json").read_text(encoding="utf-8"))["hu"]["ui"]
    root = ctx.workdir / "proj"
    root.mkdir()
    (root / "conventions.md").write_text(conventions(), encoding="utf-8")
    (root / ".gitignore").write_text("*.log\n", encoding="utf-8")
    (root / "specs").mkdir()
    (root / "specs" / "roadmap.md").write_text("# Roadmap\n", encoding="utf-8")
    git(root, "init", "-q", "-b", "main")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    git(root, "switch", "-q", "-c", "feature/cycle-01-x")
    c = root / "specs" / "cycle-01-x"
    c.mkdir()
    (c / "spec.md").write_text("# Spec\n\n**Státusz:** `Tervezésre kész`\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: spec")
    r = script(ctx, "cycle-status.py", "specs/cycle-01-x", cwd=root)
    text = (r.stdout or "") + (r.stderr or "")
    if "feature/cycle-01-x" in text and ("⚠" in text and "git switch" in text):
        problems.append(f"on the cycle's branch: a warning — {text.strip()[-300:]}")
    git(root, "switch", "-q", "main")
    (c / "run.log").parent.mkdir(parents=True, exist_ok=True)
    (c / "run.log").write_text("remnant\n", encoding="utf-8")
    r = script(ctx, "cycle-status.py", "specs/cycle-01-x", cwd=root)
    expect(r, 0, "git switch feature/cycle-01-x", problems=problems, label="wrong branch")
    if keys["s_not_run"] in (r.stdout or ""):
        problems.append(f"wrong branch: '{keys['s_not_run']}' in the output")
    r = script(ctx, "cycle-status.py", cwd=root)
    expect(r, 0, "cycle-01-x", "feature/cycle-01-x", problems=problems, label="list")
    r = script(ctx, "main-ahead-check.py", "--skill", "as-cycle-status", cwd=root)
    expect(r, 0, "feature/cycle-01-x", problems=problems, label="main-ahead-check")
    for lang_, needle in (("hu", "git rev-parse --abbrev-ref HEAD"), ("en", "git rev-parse --abbrev-ref HEAD")):
        body = (ROOT / "prompts" / f"skills-{lang_}" / "cycle-status.md").read_text(encoding="utf-8")
        if needle not in body:
            problems.append(f"skills-{lang_}/cycle-status.md: no branch check")
    return done(ctx, problems)

EV_PLAN = ("## {environment_coords}\n\n**{f_target_env}:** dev01 (remote)\n\n"
           "## {testing_strategy}\n\n### {plan_test_scenarios}\n\n#### TS-01 {tag}— Bejelentkezés mockkal\n\n"
           "| # | Lépés | Hívás | Elvárt |\n|---|---|---|---|\n| 1 | hívás | `curl https://localhost:8443/login` | 200 |\n")


def _ag_ev5_local_tag(ctx):
    """`EV5` (a `TS-NN` lépései): a `[local]` címkés, a címben a szó nélküli forgatókönyv
    lokális hívása nem találat; címke és szó nélkül `EV5`."""
    cases = [{"check": "ev5", "secs": ["environment_coords", "testing_strategy", "plan_test_scenarios"],
              "flds": ["f_target_env"], "plan": EV_PLAN.replace("{tag}", tag)}
             for tag in ("[local] ", "")]
    r, got = _ag_probe(ctx, cases)
    problems = []
    ev5 = [[x for x in g if x[0] == "EV5"] for g in got] if got is not None else None
    if r.returncode != 0 or ev5 != [[], [["EV5", "03"]]]:
        problems.append(f"EV5: rc={r.returncode} {got} — {(r.stderr or '').strip()[-300:]}")
    return done(ctx, problems)


TI_PLAN = ("## {test_specification}\n\n### {unit_tests}\n\nA régi viselkedést a cycle-02 TC-12 tesztje fedi.\n\n"
           "| TC-ID | Mit | Bemenet | Elvárt |\n|---|---|---|---|\n{rows}")


TI_COVERAGE = ("\n### {spec_coverage}\n\n| Spec | Terv | Kategória |\n|---|---|---|\n"
               "| DoD-01 | `TS-01`, `TC-01` | unit |\n| DoD-02 | `TS-02`, `TC-02` | unit |\n")


def _ag_ti1_reference(ctx):
    """`TI1`: egy szövegbeli `TC-12` hivatkozás mellett a `TC-01`–`TC-03` tábla nem hézagos;
    egy valódi táblabeli hézag (`TC-01`, `TC-03`) `TI1` — és mert a `Spec-lefedettség` `TC-02`-re
    mutat, egy második `TI1`; a csak `TC-01`-es teszt-tábla mellett a `TC-02` hivatkozás (a tábla
    máshová írva) `TI1`."""
    full = "| TC-01 | a | b | c |\n| TC-02 | a | b | c |\n| TC-03 | a | b | c |\n"
    gap = "| TC-01 | a | b | c |\n| TC-03 | a | b | c (lásd TC-02) |\n"
    secs = ["test_specification", "unit_tests", "spec_coverage"]
    cases = [{"check": "ti1", "secs": secs, "plan": TI_PLAN.replace("{rows}", rows) + TI_COVERAGE}
             for rows in (full, gap, "| TC-01 | a | b | c |\n")]
    r, got = _ag_probe(ctx, cases)
    problems = []
    if r.returncode != 0 or got != [[], [["TI1", "03"], ["TI1", "03"]], [["TI1", "03"]]]:
        problems.append(f"TI1: rc={r.returncode} {got} — {(r.stderr or '').strip()[-300:]}")
    return done(ctx, problems)


TR_INV_U1 = ("# TI-U-0001 — Az egészség-végpont\n\n- **Környezet:** local\n"
             "- **Futtató parancs:** `python3 -m pytest test/unit/test_health.py::test_up -q`\n"
             "- **Forrás-ciklus:** cycle-01\n")
TR_INV_U2 = "# TI-U-0002 — Régi\n\n- **Állapot:** Kivezetve — cycle-02\n- **Forrás-ciklus:** cycle-01\n"
TR_INV_M1 = "# TI-M-0001 — Kézi ellenőrzés\n\n- **Környezet:** remote\n- **Forrás-ciklus:** cycle-01\n"
TR_FILES = {"docs-generated/test-inventory/unit/TI-U-0001.md": TR_INV_U1,
            "docs-generated/test-inventory/unit/TI-U-0002.md": TR_INV_U2,
            "docs-generated/test-inventory/manual/TI-M-0001.md": TR_INV_M1}
TR_PLAN = ("## {plan_test_scenarios}\n\n#### TS-01 [local] — a\n\nx\n\n"
           "## {machine_run_table}\n\n" + DT_HEAD.replace("{", "{{").replace("}", "}}") + "{row}"
           "\n## {regression_impact}\n\n| TI | Tesztfájl | Miért |\n|---|---|---|\n{reg}\n"
           "## {test_specification}\n\n### {unit_tests}\n\n#### `test/unit/test_health.py` {head}\n\nx\n\n"
           "### {spec_coverage}\n\n| Spec | Terv | Szint |\n|---|---|---|\n{cov}")


def _ag_tr_reuse(ctx):
    """`TR1`–`TR4` — a meglévő teszt újrahasznosítása: leltár nélkül a `TI-U-0001` hivatkozás `TR1`; a
    leltárral a helyes terv (a fájl-blokk és a regressziós sor a `TI-U-0001`-et nevezi, a `unit` kategória
    `validate` fázisban fut, a `Spec-lefedettség` sora csak `TI-U-0001`-et nevez — `TS7` nélkül) tiszta; a
    rossz tervben a kivezetett `TI-U-0002` és a nem létező `TI-U-0009` `TR1`, a meg nem nevezett fájl-blokk
    `TR2`, a regressziós sor `TR3`, a csak `implement` fázisú `unit` sor mellett a `TI-U-0001` `TR4`; a kézi
    (minta nélküli) kategória `TI-M-0001` tétele `TR4` nélkül (kézzel hajtják végre)."""
    secs = ["plan_test_scenarios", "machine_run_table", "regression_impact", "test_specification", "unit_tests",
            "spec_coverage"]
    files = dict({"test/unit/test_health.py": "def test_up():\n    pass\n",
                  "conventions.md": TIC_CONV.format(u="`U`")}, **TR_FILES)
    good = TR_PLAN.replace("{row}", "| unit | gyors | — | `python3 -c pass` | — | junit | — | local | validate |\n") \
        .replace("{reg}", "| TI-U-0001 | `test/unit/test_health.py` | a végpont változik |") \
        .replace("{head}", "(bővítés: TI-U-0001)").replace("{cov}", "| DoD-01 | `TI-U-0001` | unit |\n| DoD-02 | `TI-M-0001` | kézi |\n")
    bad = TR_PLAN.replace("{row}", "| unit | gyors | — | `python3 -c pass` | — | junit | — | local | implement |\n") \
        .replace("{reg}", "| — | `test/unit/test_health.py` | a végpont változik |") \
        .replace("{head}", "(új)").replace("{cov}", "| DoD-01 | `TS-01`, `TI-U-0001`, `TI-U-0002`, `TI-U-0009` | unit |\n")
    cases = [{"check": "tr", "secs": secs, "plan": good, "files": {k: None for k in files}},
             {"check": "tr", "secs": secs, "plan": good, "files": files},
             {"check": "tr", "secs": secs, "plan": bad, "files": files}]
    r, got = _ag_probe(ctx, cases)
    problems = []
    want = [[["TR1", "03b"]], [], [["TR1", "03b"], ["TR1", "03b"], ["TR2", "03b"], ["TR3", "03b"], ["TR4", "03b"]]]
    if r.returncode != 0 or got != want:
        problems.append(f"TR: rc={r.returncode} {got} — {(r.stderr or '').strip()[-300:]}")
    return done(ctx, problems)


P4_TASKS = ("## 1. Csoport — plan [P-A], [P-B]\n\n- [ ] T001 [GREEN] a — `src/a.py` — plan [P-A]\n{row}"
            "\n## {plan_coverage}\n\n| Plan | Taskok | Csoport |\n|---|---|---|\n"
            "| `[P-A]` a | T001 | 1 |\n| `[P-B]` b | {cell} | 1 |\n")


def _ag_p4_deleted_task(ctx):
    """`P4`: a `Plan-lefedettség` tábla sora egy nem létező (törölt) taskra mutat — a terv-
    szekció a tábla említése mögött task nélkül maradna; a meglévő taskkal és az indokolt,
    task nélküli sorral nincs találat."""
    row = "- [ ] T002 [GREEN] b — `src/b.py` — plan [P-B]\n"
    def case(tasks_row, cell, referenced):
        return {"check": "p4", "secs": ["plan_coverage"], "known": ["P-A", "P-B"], "referenced": referenced,
                "plan": P4_TASKS.replace("{row}", tasks_row).replace("{cell}", cell)}
    cases = [case(row, "T002", ["P-A", "P-B"]),
             case("", "T002", ["P-A"]),
             case("", "— nincs külön task: a T001 fedi", ["P-A"])]
    r, got = _ag_probe(ctx, cases)
    problems = []
    if r.returncode != 0 or got != [[], [["P4", "04"]], []]:
        problems.append(f"P4: rc={r.returncode} {got} — {(r.stderr or '').strip()[-300:]}")
    return done(ctx, problems)


def _ag_analyzed_state_sha(ctx):
    """`RC8` (`Elemzett állapot`): a fő branch SHA-ja zöld; a ciklus ágának csúcsa — nem a fő
    branch története — `RC8`; a fő branch egy később meghaladott csúcsa zöld; `—` kimarad."""
    root = ctx.workdir / "repo"
    root.mkdir()
    git(root, "init", "-q", "-b", "main")
    (root / "a.txt").write_text("a\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "a")
    old_main = git(root, "rev-parse", "--short", "HEAD").stdout.strip()
    git(root, "checkout", "-q", "-b", "feature/cycle-01-x")
    (root / "specs" / "cycle-01-x").mkdir(parents=True)
    (root / "specs" / "cycle-01-x" / "spec.md").write_text("# S\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 02-spec")
    tip = git(root, "rev-parse", "--short", "HEAD").stdout.strip()
    git(root, "checkout", "-q", "main")
    (root / "b.txt").write_text("b\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "b")
    new_main = git(root, "rev-parse", "--short", "HEAD").stdout.strip()
    git(root, "checkout", "-q", "feature/cycle-01-x")
    probe = ("import importlib.util, json, sys\n"
             "sys.path.insert(0, sys.argv[1])\n"
             "spec = importlib.util.spec_from_file_location('agc', sys.argv[1] + '/analyze-gate-check.py')\n"
             "agc = importlib.util.module_from_spec(spec); spec.loader.exec_module(agc)\n"
             "from pathlib import Path\n"
             "class F:\n"
             "    def __init__(self): self.items = []\n"
             "    def add(self, rule, phase, msg): self.items.append([rule, phase])\n"
             "out = []\n"
             "for value in json.loads(sys.argv[2]):\n"
             "    f = F(); agc.check_analyzed_state(Path('specs/cycle-01-x'), value, f); out.append(f.items)\n"
             "print(json.dumps(out))\n")
    values = [f"main @ `{new_main}` · ciklus ág `feature/cycle-01-x` @ `{tip}`",
              f"main @ `{tip}` · ciklus ág `feature/cycle-01-x` @ `{tip}`",
              f"main @ `{old_main}` · ciklus ág `feature/cycle-01-x` @ `{tip}`", "—"]
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS), json.dumps(values)], cwd=root,
                stdin_devnull=True, timeout=60)
    try:
        got = json.loads(r.stdout)
    except ValueError:
        got = None
    want = [[], [["RC8", "05"]], [], []]
    return done(ctx, [] if got == want else [f"RC8: rc={r.returncode} {got} (várt: {want}) — "
                                              f"{(r.stderr or '').strip()[-300:]}"])

def _ag_s3_code_only(ctx):
    """`S3` a kód-fél lezárásakor (`--plan-code-only`): a `Fordított lefedettség` `[P-…]`
    nélküli, a címsorokból sem feloldható sora `S3` (célfázis `03`); az azonosított sor nem."""
    plan = ("## {reverse_coverage}\n\n| Szekció | Forrás |\n|---|---|\n| `[P-A]` a | DoD-01 |\n{extra}")
    cases = [{"check": "s3_code", "secs": ["reverse_coverage"], "plan": plan.replace("{extra}", extra)}
             for extra in ("", "| `Regressziós ellenőrzés` b | DoD-02 |\n")]
    r, got = _ag_probe(ctx, cases)
    problems = []
    if r.returncode != 0 or got != [[], [["S3", "03"]]]:
        problems.append(f"S3: rc={r.returncode} {got} — {(r.stderr or '').strip()[-300:]}")
    return done(ctx, problems)

def _cs_send_back(ctx):
    """A `cycle-status.py` a nyitott visszaküldött tételt kiírja (a konzolon és a `--write`
    fájlban), a célfázis parancsával; a lezártat nem."""
    problems = []
    root, c = _nx_state(ctx)
    (root / c / "plan-input-from-next.md").write_text(NX_PLAN, encoding="utf-8")
    (root / c / "spec-input-from-next.md").write_text(
        NX_SPEC.format(m="x", note=" → beépítve: spec.md"), encoding="utf-8")
    r = script(ctx, "cycle-status.py", c, cwd=root)
    expect(r, 0, "Visszaküldve", "/as-write-test-plan input: @specs/cycle-01-slugify",
           problems=problems, label="konzol")
    r = script(ctx, "cycle-status.py", c, "--write", cwd=root)
    text = (root / c / "cycle-status.md").read_text(encoding="utf-8")
    lines = [ln for ln in text.splitlines() if ln.startswith("**Visszaküldve:**")]
    if r.returncode != 0 or len(lines) != 1 or "célfázis: 03b" not in lines[0]:
        problems.append(f"--write: rc={r.returncode}, a sorok: {lines}")
    return done(ctx, problems)



# ── review-diff — a kódreview bemenete a keret fájljai nélkül ────────────────

RDF_OUT = "specs/cycle-01-x/test-report/validate/round-01/review-input/review.diff"


def _rdf_registry(root, files):
    reg = {"schema": 2, "files": {rel: "0" * 64 for rel in files}}
    (root / ".claude" / "alespec-install.json").write_text(json.dumps(reg), encoding="utf-8")


def _rdf_heads(text):
    return sorted(set(re.findall(r"^diff --git a/(\S+) b/", text, re.MULTILINE)))


def _rdf_framework_files(ctx):
    """A ciklus ága egy forrásfájlt, a `conventions.md`-t, két felsorolt keretfájlt (`.ci/x.sh`,
    `.claude/skills/…`), egy `.alespec-env/` fájlt, a nyilvántartást és a `.alespec-hooks/sandbox.sh`-t
    változtatja, és egy, a fő ág nyilvántartásában még szereplő keretfájlt töröl (újratelepítés);
    utána egy commitolatlan forrásváltozás, egy új, nem követett forrásfájl és egy új `.gitignore`. A
    diffben csak a forrásfájlok és a `sandbox.sh` áll (a `.gitignore` nem kód); a `review-input/` nem látszik a `git status`-ban; a `--since`
    csak a pillanatkép utáni változást adja; rossz `--out` és ismeretlen `--target` → `exit 2`."""
    files = {"src/a.py": "A = 1\n", ".ci/x.sh": "echo 1\n", ".ci/old.sh": "echo old\n",
             ".claude/skills/x/SKILL.md": "# x\n", ".alespec-env/deploy.env": "X=1\n",
             ".alespec-hooks/sandbox.sh": "exit 0\n", ".alespec-hooks/README.md": "# hook\n"}
    root = ctx.workdir / "proj"
    root.mkdir(parents=True, exist_ok=True)
    (root / ".claude").mkdir()
    _rdf_registry(root, [".ci/x.sh", ".ci/old.sh", ".claude/skills/x/SKILL.md", ".alespec-hooks/README.md"])
    root = project(ctx, conventions(), files=files, branch="feature/cycle-01-x")
    for rel, text in {"src/a.py": "A = 2\n", ".ci/x.sh": "echo 2\n", ".claude/skills/x/SKILL.md": "# y\n",
                      ".alespec-env/deploy.env": "X=2\n", ".alespec-hooks/sandbox.sh": "deploy-sandbox\n",
                      ".alespec-hooks/README.md": "# hook 2\n"}.items():
        (root / rel).write_text(text, encoding="utf-8")
    (root / "conventions.md").write_text(conventions() + "\n<!-- 08 -->\n", encoding="utf-8")
    (root / ".ci" / "old.sh").unlink()
    _rdf_registry(root, [".ci/x.sh", ".claude/skills/x/SKILL.md", ".alespec-hooks/README.md"])
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 06-implement")
    (root / "src" / "a.py").write_text("A = 2\nB = 'commitolatlan'\n", encoding="utf-8")
    (root / "src" / "new.py").write_text("N = 1\n", encoding="utf-8")
    (root / ".gitignore").write_text("tmp-out/\n", encoding="utf-8")   # egy tesztfutás termékének kizárása: nem kód
    problems = []
    r = script(ctx, "review-diff.py", "--target", "main", "--out", RDF_OUT, cwd=root)
    expect(r, 0, "review diff: 3 ", "kimaradt 7 keretfájl", problems=problems, label="a teljes diff")
    out = root / RDF_OUT
    text = out.read_text(encoding="utf-8") if out.is_file() else ""
    heads = _rdf_heads(text)
    if heads != [".alespec-hooks/sandbox.sh", "src/a.py", "src/new.py"]:
        problems.append(f"a diff fájljai: {heads}")
    if "commitolatlan" not in text:
        problems.append("a commitolatlan forrásváltozás nincs a diffben")
    status = git(root, "status", "--porcelain", "--untracked-files=all").stdout
    if "review-input" in status:
        problems.append(f"a review-input/ látszik a git status-ban: {status.strip()}")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 07-validate")
    snap = git(root, "stash", "create").stdout.strip() or git(root, "rev-parse", "HEAD").stdout.strip()
    (root / "src" / "a.py").write_text("A = 3\n", encoding="utf-8")
    quick = "specs/cycle-01-x/test-report/validate/round-02/review-input/review.diff"
    r = script(ctx, "review-diff.py", "--target", "main", "--since", snap, "--out", quick, cwd=root)
    expect(r, 0, "review diff: 1 ", problems=problems, label="--since")
    q = root / quick
    heads = _rdf_heads(q.read_text(encoding="utf-8")) if q.is_file() else []
    if heads != ["src/a.py"]:
        problems.append(f"--since: a diff fájljai: {heads}")
    expect(script(ctx, "review-diff.py", "--target", "main", "--out", "x/review.diff", cwd=root), 2,
           "review-input/", problems=problems, label="rossz --out")
    expect(script(ctx, "review-diff.py", "--target", "nincs-ilyen", "--out", RDF_OUT, cwd=root), 2,
           "nincs-ilyen", problems=problems, label="ismeretlen --target")
    return done(ctx, problems)


def _ff_platform_dirs(ctx):
    """A `framework_files.py` platform-mappái az `install-helper.py` `SCRIPTS_DIR_BY_PLATFORM`
    szülőmappái — az `install-helper.py` nem települ, ezért a modul saját konstanst tart."""
    import ast
    tree = ast.parse((SCRIPTS / "install-helper.py").read_text(encoding="utf-8"))
    table = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "SCRIPTS_DIR_BY_PLATFORM"
                                                for t in node.targets):
            table = ast.literal_eval(node.value)
    sys.path.insert(0, str(SCRIPTS))
    try:
        import framework_files as ff
    finally:
        sys.path.pop(0)
    problems = []
    if table is None:
        problems.append("az install-helper.py-ban nincs SCRIPTS_DIR_BY_PLATFORM")
    else:
        want = {Path(v).parent.as_posix() for v in table.values()}
        if want != set(ff.PLATFORM_DIRS):
            problems.append(f"a platform-mappák eltérnek: install-helper {sorted(want)}, "
                            f"framework_files {sorted(ff.PLATFORM_DIRS)}")
    return done(ctx, problems)


# ── az előrevett ciklus: `_priority`, `cycle-renumber.py`, a keresések átszámozás után ──────────

RN_ROADMAP = ("# Roadmap\n\n## Cycle 12 — A ✅\n\n- x\n\n## Cycle 13 — Fut\n\n- y\n\n"
              "## Cycle 14 — Terv\n\nElőfeltétel: Cycle 13\n")


def _rn_cycle(root, branch, folder, subjects, base="main", code=False):
    """Egy ciklus-ág: a mappában `spec.md`, a tárgyak szerinti commitok (a mappát érintik); `code` →
    egy `specs/`-en kívüli commit is (a `06`–`09` sáv)."""
    git(root, "switch", "-q", "-c", branch, base)
    d = root / "specs" / folder
    d.mkdir(parents=True, exist_ok=True)
    for i, subj in enumerate(subjects):
        (d / "spec.md").write_text(f"# Spec\n\n{i}\n", encoding="utf-8")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", subj)
    if code:
        (root / "src").mkdir(exist_ok=True)
        (root / "src" / f"{folder}.py").write_text("x = 1\n", encoding="utf-8")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", subjects[0].split(":")[0] + ": T001 - kód")
    git(root, "switch", "-q", "main")


def _rn_repo(ctx, remote=False, conv=None):
    """A futó 13-as (a sávban: kódot commitolt) a saját ágán; a roadmapon a 14 tervezett."""
    root = project(ctx, conv or conventions(), remote=remote, files={"specs/roadmap.md": RN_ROADMAP})
    _rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut", ["cycle-13: 02-spec", "cycle-13: 05-analyze"], code=True)
    return root


def _rn(ctx, root, *args, cwd=None):
    r = script(ctx, "cycle-renumber.py", *args, "--json", cwd=cwd or root)
    try:
        return r, json.loads(r.stdout)
    except ValueError:
        return r, {}


def _show(root, rev, path):
    r = git(root, "show", f"{rev}:{path}")
    return r.stdout if r.returncode == 0 else None


def _heads(text):
    return [l.split(" — ")[0].replace("## ", "") for l in (text or "").splitlines() if l.startswith("## Cycle")]


def _branches(root):
    return set(git(root, "for-each-ref", "--format=%(refname:short)", "refs/heads/").stdout.split())


def _cids_priority_tag(ctx):
    """A `_priority` címke: bontás, mappanév, nem `PATCH` (a `version-bump.py` lépése `MINOR`), a
    a ciklus-azonosító (`plugin_loader.cycle_token`) `cycle-13-priority`."""
    probe = ("import sys; sys.path.insert(0, sys.argv[1]); "
             "import cycle_ids as c, plugin_loader as pl\n"
             "x = c.split('cycle-13_priority_quick-flow_x')\n"
             "print(x['id'], x['priority'], x['quick_flow'], x['bugfix'], x['slug'])\n"
             "print(c.folder((13,), 'x', priority=True), c.is_bugfix_tagged('cycle-13_priority_x'))\n"
             "print(pl.cycle_token('specs/cycle-13_priority_x'))\n")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS)], stdin_devnull=True, timeout=60)
    want = "(13,) True True False x\ncycle-13_priority_x False\ncycle-13-priority\n"
    problems = [] if r.stdout == want else [f"cycle_ids/cycle_token: {r.stdout!r} {r.stderr[-200:]!r}"]
    root = project(ctx, conventions(), files={"VERSION": "1.4.0\n", "specs/cycle-13_priority_x/plan.md": "# P\n"})
    r = script(ctx, "version-bump.py", "specs/cycle-13_priority_x", "--dry-run", cwd=root)
    if "1.5.0" not in (r.stdout or "") or "PATCH" in (r.stdout or ""):
        problems.append(f"version-bump: rc={r.returncode} {(r.stdout or r.stderr).strip()[-240:]}")
    return done(ctx, problems)


def _crn_insert_before_running(ctx):
    """A futó 13 → 14 (mappa, ág, roadmap, napló, `suspended.md`, a commit tárgya), a csak távoli
    tervezési ág (14) → 15 helyi követő ággal és a pusholt ágak listájában, a roadmap-only 14 → 15…;
    az új `13_priority` ág a fő ágról, a futó ág roadmapjával és naplójával; a script nem pushol."""
    root = _rn_repo(ctx, remote=True)
    rm = RN_ROADMAP.replace("## Cycle 14 — Terv", "## Cycle 14 — Tervezés\n\n## Cycle 15 — Terv")
    (root / "specs/roadmap.md").write_text(rm, encoding="utf-8")
    git(root, "commit", "-q", "-am", "roadmap"); git(root, "push", "-q", "origin", "main")
    git(root, "switch", "-q", "feature/cycle-13-fut"); git(root, "merge", "-q", "--no-edit", "main")
    git(root, "switch", "-q", "main")
    _rn_cycle(root, "feature/cycle-14-tervezes", "cycle-14-tervezes", ["cycle-14: 02-spec"])
    git(root, "push", "-q", "origin", "feature/cycle-14-tervezes")
    git(root, "branch", "-q", "-D", "feature/cycle-14-tervezes")
    remote_before = git(root, "ls-remote", "origin").stdout
    problems = []
    r, d = _rn(ctx, root, "--insert", "surgos")
    if r.returncode != 0:
        return done(ctx, [f"rc={r.returncode} {d.get('stopped') or (r.stdout + r.stderr)[-300:]}"])
    br = _branches(root)
    if not {"feature/cycle-14-fut", "feature/cycle-15-tervezes", "feature/cycle-13_priority_surgos"} <= br \
            or {"feature/cycle-13-fut", "feature/cycle-14-tervezes"} & br:
        problems.append(f"ágak: {sorted(br)}")
    run = "feature/cycle-14-fut"
    if _show(root, run, "specs/cycle-14-fut/spec.md") is None or _show(root, run, "specs/cycle-13-fut/spec.md"):
        problems.append("a futó ciklus mappája nem `cycle-14-fut`")
    rmt = _show(root, run, "specs/roadmap.md") or ""
    if _heads(rmt) != ["Cycle 12", "Cycle 14", "Cycle 15", "Cycle 16"] or "Előfeltétel: Cycle 14" not in rmt:
        problems.append(f"a futó ág roadmapja: {_heads(rmt)} — {rmt[-200:]!r}")
    log = _show(root, run, "specs/renumber-log.md") or ""
    if "`cycle-13-fut` → `cycle-14-fut`" not in log or "`feature/cycle-14-tervezes` → `feature/cycle-15-tervezes`" not in log:
        problems.append(f"a napló: {log[-300:]!r}")
    susp = _show(root, run, "specs/cycle-14-fut/suspended.md") or ""
    if "Előrevett ciklus" not in susp or "cycle-13_priority_surgos" not in susp:
        problems.append(f"suspended.md: {susp!r}")
    subj = git(root, "log", "-1", "--format=%s", run).stdout.strip()
    if subj != "cycle-14: renumber (cycle-13 → cycle-14)":
        problems.append(f"a commit tárgya: {subj!r}")
    if _show(root, "feature/cycle-15-tervezes", "specs/renumber-log.md") != log:
        problems.append("a tervezési ág naplója eltér")
    head = git(root, "symbolic-ref", "--short", "HEAD").stdout.strip()
    if head != "feature/cycle-13_priority_surgos" or git(root, "rev-parse", "HEAD").stdout != git(root, "rev-parse", "main").stdout:
        problems.append(f"az új ág: {head}")
    if (root / "specs/roadmap.md").read_text(encoding="utf-8") != rmt or \
            (root / "specs/renumber-log.md").read_text(encoding="utf-8") != log:
        problems.append("az új ág roadmapja / naplója nem a futó ágé")
    if not (root / "specs/cycle-13_priority_surgos").is_dir():
        problems.append("az új mappa hiányzik")
    if "Cycle 14" not in str((d.get("opened") or {}).get("roadmap_insert_before")):
        problems.append(f"roadmap_insert_before: {d.get('opened')}")
    if {"old": "feature/cycle-14-tervezes", "new": "feature/cycle-15-tervezes"} not in d.get("pushed", []):
        problems.append(f"pushed: {d.get('pushed')}")
    if git(root, "ls-remote", "origin").stdout != remote_before:
        problems.append("a script pusholt")
    return done(ctx, problems)


def _crn_insert_twice(ctx):
    """A `13_priority` futása közben újabb beszúrás → az új `13_priority`, a régi `14_priority`, az
    eredeti `15`; plugint nem hív (a takarítás az `after_validate`-é); az első beszúrás
    után a fő ágról nyitott tervezési ág a teljes naplót viseli, eltolt roadmappal; az új ág roadmapja és
    naplója a futó ág változata; a beolvasztások során a naplón és a roadmapon nincs ütközés."""
    root = project(ctx, conventions(),
                   files={"specs/roadmap.md": RN_ROADMAP.split("## Cycle 14")[0].rstrip() + "\n"})
    _rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut", ["cycle-13: 05-analyze"], code=True)
    problems = []
    r, d = _rn(ctx, root, "--insert", "elso")
    if r.returncode != 0:
        return done(ctx, [f"első: rc={r.returncode} {d.get('stopped') or (r.stdout + r.stderr)[-300:]}"])
    p1 = root / "specs/cycle-13_priority_elso"
    rm = (root / "specs/roadmap.md").read_text(encoding="utf-8")
    (root / "specs/roadmap.md").write_text(rm.replace("## Cycle 14 — Fut", "## Cycle 13 — Első (priority)\n\n## Cycle 14 — Fut"),
                                           encoding="utf-8")
    (p1 / "cycle-design-input.md").write_text("# Bemenet\n\n**Felfüggesztett ciklus:** `cycle-14-fut`\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: add-cycle-before-current")
    (root / "src").mkdir(exist_ok=True)
    (root / "src/p1.py").write_text("y = 1\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: T001 - első")
    git(root, "switch", "-q", "main")
    _rn_cycle(root, "feature/cycle-15-uj", "cycle-15-uj", ["cycle-15: 01-cycles"])
    git(root, "switch", "-q", "feature/cycle-15-uj")
    (root / "specs/roadmap.md").write_text((root / "specs/roadmap.md").read_text(encoding="utf-8") + "\n## Cycle 15 — Új\n",
                                           encoding="utf-8")
    git(root, "commit", "-q", "-am", "cycle-15: 01-cycles roadmap")
    git(root, "switch", "-q", "feature/cycle-13_priority_elso")
    r, d = _rn(ctx, root, "--insert", "masodik")
    if r.returncode != 0:
        return done(ctx, [f"második: rc={r.returncode} {d.get('stopped') or (r.stdout + r.stderr)[-300:]}"])
    br = _branches(root)
    want = {"feature/cycle-13_priority_masodik", "feature/cycle-14_priority_elso", "feature/cycle-15-fut", "feature/cycle-16-uj"}
    if not want <= br:
        problems.append(f"ágak: {sorted(br)}")
    if "forget" in r.stdout or "Sonar" in r.stdout:
        problems.append(f"az átszámozás plugint hívott — {r.stdout[-300:]}")
    run_rm = _show(root, "feature/cycle-14_priority_elso", "specs/roadmap.md")
    run_log = _show(root, "feature/cycle-14_priority_elso", "specs/renumber-log.md") or ""
    if len(cycle_rows(run_log)) != 2:
        problems.append(f"a futó ág naplója: {run_log!r}")
    for b in ("feature/cycle-15-fut", "feature/cycle-16-uj"):
        if _show(root, b, "specs/renumber-log.md") != run_log:
            problems.append(f"{b}: a napló nem a teljes sorozat")
    plan_rm = _show(root, "feature/cycle-16-uj", "specs/roadmap.md")
    if _heads(plan_rm) != ["Cycle 12", "Cycle 15", "Cycle 16"]:
        problems.append(f"a tervezési ág roadmapja: {_heads(plan_rm)}")
    inp = _show(root, "feature/cycle-14_priority_elso", "specs/cycle-14_priority_elso/cycle-design-input.md") or ""
    if "cycle-15-fut" not in inp:
        problems.append(f"a felfüggesztett ciklus mezője nem tolódott: {inp!r}")
    if (root / "specs/roadmap.md").read_text(encoding="utf-8") != run_rm or \
            (root / "specs/renumber-log.md").read_text(encoding="utf-8") != run_log:
        problems.append("az új ág roadmapja / naplója nem a futó ágé")
    # a második előrevett beolvad; utána a tervezési ág behozza a fő ágat
    rm = (root / "specs/roadmap.md").read_text(encoding="utf-8")
    (root / "specs/roadmap.md").write_text(rm.replace("## Cycle 14 — Első", "## Cycle 13 — Második (priority) ✅\n\n## Cycle 14 — Első"),
                                           encoding="utf-8")
    (root / "specs/cycle-13_priority_masodik/cycle-design-input.md").write_text("# B\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: add-cycle-before-current")
    git(root, "switch", "-q", "main")
    m = git(root, "merge", "-q", "--no-ff", "-m", "merge 13p", "feature/cycle-13_priority_masodik")
    if m.returncode != 0:
        problems.append(f"a második előrevett beolvasztása: {m.stdout}{m.stderr}")
    git(root, "switch", "-q", "feature/cycle-16-uj")
    m = git(root, "merge", "-q", "--no-edit", "main")
    if m.returncode != 0:
        unmerged = git(root, "diff", "--name-only", "--diff-filter=U").stdout.split()
        if unmerged != ["specs/roadmap.md"]:
            problems.append(f"a tervezési ág szinkronja: ütköző fájlok {unmerged}")
        rr = script(ctx, "roadmap-merge.py", cwd=root)
        if rr.returncode != 0:
            problems.append(f"roadmap-merge: rc={rr.returncode} {(rr.stdout + rr.stderr)[-300:]}")
    heads = _heads((root / "specs/roadmap.md").read_text(encoding="utf-8"))
    if heads != ["Cycle 12", "Cycle 13", "Cycle 14", "Cycle 15", "Cycle 16"]:
        problems.append(f"a szinkron utáni roadmap: {heads}")
    return done(ctx, problems)


def cycle_rows(text):
    return [l for l in (text or "").splitlines() if re.match(r"^\|\s*\d+\s*\|", l)]


def _crn_stops(ctx):
    """Megállás változás nélkül: nyitott hibajavító ciklus előtte, alsorszámos futó, ciklusvégen tartó
    futó (`08-doc-sync`), piszkos munkafa; a munkafás ciklus a munkafában dolgozódik fel."""
    problems = []

    def frozen(root):
        return git(root, "for-each-ref", "--format=%(refname) %(objectname)").stdout

    def case(label, prep, needle):
        sub = ctx.workdir / label
        sub.mkdir()
        root = project(_Sub(ctx, sub), conventions(), files={"specs/roadmap.md": RN_ROADMAP})
        prep(root)
        before = frozen(root)
        r, d = _rn(ctx, root, "--insert", "x")
        if r.returncode != 1 or needle not in (d.get("stopped") or "") or frozen(root) != before:
            problems.append(f"{label}: rc={r.returncode} {d.get('stopped') or (r.stdout + r.stderr)[-200:]}")

    case("bugfix", lambda root: (_rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut", ["cycle-13: 05-analyze"], code=True),
                                 _rn_cycle(root, "feature/cycle-12.1_bugfix_y", "cycle-12.1_bugfix_y", ["cycle-12.1: report-bug"])),
         "cycle-12.1_bugfix_y")

    def sub_running(root):
        _rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut", ["cycle-13: 05-analyze"])
        git(root, "switch", "-q", "feature/cycle-13-fut")
        (root / "specs/cycle-13-fut/suspended.md").write_text("# F\n\n**Hibajavító ciklus:** `cycle-12.1_bugfix_y`\n", encoding="utf-8")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: suspended (report-bug)")
        git(root, "switch", "-q", "main")
        _rn_cycle(root, "feature/cycle-12.1_bugfix_y", "cycle-12.1_bugfix_y", ["cycle-12.1: report-bug"], code=True)
    case("alsorszam", sub_running, "alsorszámos")
    case("ciklusveg", lambda root: _rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut",
                                             ["cycle-13: 05-analyze", "cycle-13: 08-doc-sync"], code=True), "08-doc-sync")

    def dirty(root):
        _rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut", ["cycle-13: 05-analyze"], code=True)
        (root / "conventions.md").write_text((root / "conventions.md").read_text(encoding="utf-8") + "\nx\n", encoding="utf-8")
    case("piszkos", dirty, "nem tiszta")
    # a munkafás ciklus: a script a munkafában számoz át
    sub = ctx.workdir / "munkafa"
    sub.mkdir()
    root = project(_Sub(ctx, sub), conventions(), files={"specs/roadmap.md": RN_ROADMAP})
    _rn_cycle(root, "feature/cycle-13-fut", "cycle-13-fut", ["cycle-13: 05-analyze"], code=True)
    wt = sub / "wt13"
    git(root, "worktree", "add", "-q", str(wt), "feature/cycle-13-fut")
    r, d = _rn(ctx, root, "--insert", "x")
    if r.returncode != 0 or not (wt / "specs/cycle-14-fut").is_dir() or str(wt) not in " ".join(d.get("worktrees", [])):
        problems.append(f"munkafa: rc={r.returncode} {d.get('worktrees')} {(d.get('stopped') or r.stderr)[-200:]}")
    if git(wt, "symbolic-ref", "--short", "HEAD").stdout.strip() != "feature/cycle-14-fut":
        problems.append("munkafa: az ág nem nevezték át")
    return done(ctx, problems)


class _Sub:
    """Egy `ctx` másik munkamappával (több eldobható projekt egy esetben)."""

    def __init__(self, ctx, workdir):
        self._ctx, self.workdir = ctx, workdir

    def __getattr__(self, name):
        return getattr(self._ctx, name)


def _crn_running_cycle(ctx):
    """A futó ciklus: a `06`-ban álló (kódot commitolt) 13 és egy tervezési ablakban nyitott 14 mellett
    a 13 — mindkettő tolódik; ha a sáv üres, és a `HEAD` a fő ágon áll, két aktív ciklus → megállás."""
    problems = []
    root = _rn_repo(ctx)
    _rn_cycle(root, "feature/cycle-14-terv", "cycle-14-terv", ["cycle-14: 02-spec"])
    r, d = _rn(ctx, root, "--insert", "x", "--dry-run")
    shifts = [(s["from_folder"], s["to_folder"]) for s in d.get("shifts", [])]
    if r.returncode != 0 or (d.get("running") or {}).get("folder") != "specs/cycle-13-fut" \
            or shifts != [("cycle-14-terv", "cycle-15-terv"), ("cycle-13-fut", "cycle-14-fut")]:
        problems.append(f"a sávban: rc={r.returncode} {d.get('running')} {shifts} {d.get('stopped')}")
    sub = ctx.workdir / "ures"
    sub.mkdir()
    root2 = project(_Sub(ctx, sub), conventions(), files={"specs/roadmap.md": RN_ROADMAP})
    _rn_cycle(root2, "feature/cycle-13-a", "cycle-13-a", ["cycle-13: 02-spec"])
    _rn_cycle(root2, "feature/cycle-14-b", "cycle-14-b", ["cycle-14: 02-spec"])
    r, d = _rn(ctx, root2, "--insert", "x", "--dry-run")
    if r.returncode != 1 or "feature/cycle-13-a" not in (d.get("stopped") or ""):
        problems.append(f"üres sáv, két aktív: rc={r.returncode} {d.get('stopped')}")
    return done(ctx, problems)


def _rmerge_renumbered(ctx):
    """A szinkron három változata átszámozás után: a közös ős a régi számozással, a ciklus ága és a fő ág
    a naplóval (a fő ágon az előrevett ciklus lezárt szakaszával) → ütközés nélkül, szám szerint."""
    log = ("# N\n\n| # | Dátum | Beszúrt ciklus | Küszöb | Átnevezett mappák | Átnevezett ágak |\n|---|---|---|---|---|---|\n"
           "| 1 | 2026-10-29 | `cycle-13_priority_p` | `13` | `cycle-13-a` → `cycle-14-a` | — |\n")
    base = "# Roadmap\n\n## Cycle 12 — A ✅\n\n- x\n\n## Cycle 13 — Fut\n\n- [ ] y\n"
    ours = "# Roadmap\n\n## Cycle 12 — A ✅\n\n- x\n\n## Cycle 14 — Fut\n\n- [x] y\n"
    theirs = ("# Roadmap\n\n## Cycle 12 — A ✅\n\n- x\n\n## Cycle 13 — P (priority) ✅\n\n- z\n\n"
              "## Cycle 14 — Fut\n\n- [ ] y\n")
    d = ctx.workdir
    for name, text in (("b.md", base), ("o.md", ours), ("t.md", theirs), ("ol.md", log), ("tl.md", log), ("bl.md", "")):
        (d / name).write_text(text, encoding="utf-8")
    r = script(ctx, "roadmap-merge.py", "--base", "b.md", "--ours", "o.md", "--theirs", "t.md", "--out", "out.md",
               "--base-log", "bl.md", "--ours-log", "ol.md", "--theirs-log", "tl.md", cwd=d)
    text = (d / "out.md").read_text(encoding="utf-8") if (d / "out.md").is_file() else ""
    ok = r.returncode == 0 and _heads(text) == ["Cycle 12", "Cycle 13", "Cycle 14"] and "- [x] y" in text
    return done(ctx, [] if ok else [f"rc={r.returncode} {_heads(text)} — {(r.stderr or '')[-300:]}"])


def _rn_manual(root, old, new, extra_branch=None):
    """Kézi átszámozás egy ágon: `git mv`, a napló sora, a `renumber` commit."""
    git(root, "mv", f"specs/{old}", f"specs/{new}")
    (root / "specs/renumber-log.md").write_text(
        "# N\n\n| # | Dátum | Beszúrt ciklus | Küszöb | Átnevezett mappák | Átnevezett ágak |\n|---|---|---|---|---|---|\n"
        f"| 1 | 2026-10-29 | `cycle-13_priority_p` | `13` | `{old}` → `{new}` | — |\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", f"cycle-14: renumber (cycle-13 → cycle-14)")


def _wsc_renumbered_base(ctx):
    """A tervezési mód alapja átszámozás után a régi számú (`cycle-13: 03a-code-plan`) commit — nem a
    `renumber` commit, és nem egy azonos számú, a ciklus mappáját nem érintő commit; a `renumber`
    commit (a mappa átnevezése, a napló) nem írás a mappán kívül."""
    root = project(ctx, conventions(), files={"specs/roadmap.md": RN_ROADMAP}, branch="feature/cycle-13-a")
    d = root / "specs/cycle-13-a"
    d.mkdir(parents=True)
    for subj in ("cycle-13: 02-spec", "cycle-13: 03a-code-plan"):
        (d / "spec.md").write_text(subj + "\n", encoding="utf-8")
        git(root, "add", "-A"); git(root, "commit", "-q", "-m", subj)
    _rn_manual(root, "cycle-13-a", "cycle-14-a")
    git(root, "branch", "-m", "feature/cycle-14-a")
    (root / "notes.txt").write_text("x\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: 03b-test-plan")
    git(root, "rm", "-q", "notes.txt"); git(root, "commit", "-q", "-m", "takarítás")
    (root / "specs/cycle-14-a/plan.md").write_text("# P\n", encoding="utf-8")
    r = script(ctx, "write-scope-check.py", "specs/cycle-14-a", "--phase", "03b", cwd=root)
    problems = []
    out = (r.stdout or "") + (r.stderr or "")
    if r.returncode != 0 or "03a-code-plan" not in out:
        problems.append(f"rc={r.returncode} — {out.strip()[-300:]}")
    return done(ctx, problems)


def _pr_renumbered_doc_sync(ctx):
    """A `08` commitja átszámozás után: a régi számú (`cycle-13: 08-doc-sync`) megtalálva, az elé szúrt
    ciklus azonos számú `08` commitja nem."""
    root = project(ctx, conventions(), branch="feature/cycle-13-a")
    d = root / "specs/cycle-13-a"
    d.mkdir(parents=True)
    (d / "spec.md").write_text("x\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: 08-doc-sync")
    want = git(root, "rev-parse", "HEAD").stdout.strip()
    _rn_manual(root, "cycle-13-a", "cycle-14-a")
    p = root / "specs/cycle-13_priority_p"
    p.mkdir(parents=True)
    (p / "spec.md").write_text("p\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: 08-doc-sync")
    probe = ("import sys, importlib.util; from pathlib import Path; sys.path.insert(0, sys.argv[1])\n"
             "spec = importlib.util.spec_from_file_location('pr', Path(sys.argv[1]) / 'pr-round.py')\n"
             "m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)\n"
             "print(m._last_doc_sync(Path('specs/cycle-14-a')))\n")
    r = ctx.run([sys.executable, "-c", probe, str(SCRIPTS)], cwd=root, stdin_devnull=True, timeout=60)
    return done(ctx, [] if r.stdout.strip() == want else [f"{r.stdout.strip()!r} (várt {want}) {r.stderr[-200:]}"])


def _cg_renumbered(ctx):
    """A `contract-guard.py` az alapot átszámozás után a régi mappából olvassa: egy átírt DoD-sor látszik."""
    root = project(ctx, conventions(), branch="feature/cycle-13-a")
    d = root / "specs/cycle-13-a"
    d.mkdir(parents=True)
    (d / "spec.md").write_text("# Spec\n\n## Definition of done\n\n- [ ] DoD-01 — régi szöveg\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: 05-analyze")
    base = git(root, "rev-parse", "HEAD").stdout.strip()
    _rn_manual(root, "cycle-13-a", "cycle-14-a")
    (root / "specs/cycle-14-a/spec.md").write_text("# Spec\n\n## Definition of done\n\n- [ ] DoD-01 — új szöveg\n",
                                                   encoding="utf-8")
    r = script(ctx, "contract-guard.py", "specs/cycle-14-a", "--base", base, cwd=root)
    out = (r.stdout or "") + (r.stderr or "")
    return done(ctx, [] if "DoD-01" in out else [f"rc={r.returncode} — {out.strip()[-300:]}"])


def _mac_suspension_priority(ctx):
    """A felfüggesztés az `Előrevett ciklus` mezőből: a fő ágon a `13` (priority) lezárt → `exit 0`;
    nyitott → `exit 1`."""
    problems = []
    for closed, code in ((True, 0), (False, 1)):
        sub = ctx.workdir / f"p{code}"
        sub.mkdir()
        rm = "# Roadmap\n\n## Cycle 13 — P (priority)" + (" ✅" if closed else "") + "\n\n## Cycle 14 — Fut\n"
        root = project(_Sub(ctx, sub), conventions(), files={
            "specs/roadmap.md": rm,
            "specs/cycle-14-fut/suspended.md": "# Felfüggesztve\n\n**Előrevett ciklus:** `cycle-13_priority_p`\n"})
        r = script(ctx, "main-ahead-check.py", "--suspension", "specs/cycle-14-fut", cwd=root)
        expect(r, code, "cycle-13_priority_p", problems=problems, label=f"lezárt={closed}")
    return done(ctx, problems)


def _pcl_priority_resume(ctx):
    """Az előrevett ciklus vége (`09`): a felfüggesztett 14-es folytatása a `cycle-design-input.md`
    `Felfüggesztett ciklus` mezőjéből — a szinkron parancsa, az előrevett ciklus figyelmeztetése."""
    keys = _rs_keys()
    root = project(ctx, conventions(), files={"specs/roadmap.md": "# Roadmap\n\n## Cycle 13 — P (priority) ✅\n\n## Cycle 14 — X\n"})
    git(root, "switch", "-q", "-c", "feature/cycle-14-x")
    s = root / "specs/cycle-14-x"
    s.mkdir(parents=True)
    (s / "spec.md").write_text("# Spec\n\n**Státusz:** Kész\n", encoding="utf-8")
    (s / "suspended.md").write_text("# F\n\n**Előrevett ciklus:** `cycle-13_priority_p`\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-14: renumber (cycle-13 → cycle-14)")
    git(root, "switch", "-q", "main"); git(root, "switch", "-q", "-c", "feature/cycle-13_priority_p")
    p = root / "specs/cycle-13_priority_p"
    p.mkdir(parents=True)
    (p / "cycle-design-input.md").write_text("# B\n\n**Felfüggesztett ciklus:** cycle-14-x · `feature/cycle-14-x` ág · "
                                             "02-write-spec\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-13: 09 - kész")
    git(root, "switch", "-q", "main")
    git(root, "merge", "-q", "--no-ff", "-m", "merge 13p", "feature/cycle-13_priority_p")
    r = script(ctx, "phase-close.py", "--phase", "09", "--result", "pass", "--cycle", "specs/cycle-13_priority_p", cwd=root)
    problems = []
    expect(r, 0, "/as-synchronize input: @specs/cycle-14-x", keys["pc_resume_warn_priority"].split(" —")[0],
           "git switch feature/cycle-14-x", problems=problems, label="09")
    return done(ctx, problems)


def _co_priority_create(ctx):
    """`--create x --priority --before 13 --flow quick-flow` aktív tervezési ág mellett → `exit 0`,
    `cycle-13_priority_quick-flow_x` (a quick-flow-őr nem fogja meg); a `--before` a `--bugfix` és a
    `--priority` nélkül, a `--priority` a `--before` nélkül `exit 2`."""
    root = project(ctx, conventions(), files={"specs/roadmap.md": "# Roadmap\n\n## Cycle 12 — A ✅\n\n## Cycle 14 — Fut\n"})
    _rn_cycle(root, "feature/cycle-14-fut", "cycle-14-fut", ["cycle-14: 02-spec"])
    problems = []
    r, d = _co(ctx, root, "--create", "x", "--priority", "--before", "13", "--flow", "quick-flow")
    if r.returncode != 0 or d.get("folder") != "specs/cycle-13_priority_quick-flow_x" or not d.get("priority") \
            or "Cycle 14" not in str(d.get("roadmap_insert_before")):
        problems.append(f"priority: rc={r.returncode} {d}")
    git(root, "switch", "-q", "main")
    for args in (("--create", "y", "--before", "13"), ("--create", "y", "--priority")):
        r, d = _co(ctx, root, *args)
        if r.returncode != 2:
            problems.append(f"{args}: rc={r.returncode} {d}")
    return done(ctx, problems)


def _co_list_open_renamed_remote(ctx):
    """A naplóban átnevezett, a távolin még álló régi ág (`feature/cycle-13-a`) nem nyitott ciklus."""
    root = project(ctx, conventions(), remote=True)
    _rn_cycle(root, "feature/cycle-13-a", "cycle-13-a", ["cycle-13: 02-spec"])
    git(root, "push", "-q", "origin", "feature/cycle-13-a")
    git(root, "switch", "-q", "feature/cycle-13-a")
    git(root, "mv", "specs/cycle-13-a", "specs/cycle-14-a")
    (root / "specs/renumber-log.md").write_text(
        "| 1 | 2026-10-29 | `cycle-13_priority_p` | `13` | `cycle-13-a` → `cycle-14-a` | "
        "`feature/cycle-13-a` → `feature/cycle-14-a` |\n", encoding="utf-8")
    git(root, "add", "-A"); git(root, "commit", "-q", "-m", "cycle-14: renumber (cycle-13 → cycle-14)")
    git(root, "branch", "-m", "feature/cycle-14-a")
    git(root, "switch", "-q", "main")
    r, d = _co(ctx, root, "--list-open")
    got = sorted(i["branch"] for i in d.get("open", []))
    return done(ctx, [] if r.returncode == 0 and got == ["feature/cycle-14-a"] else [f"rc={r.returncode} {got}"])



# ── a `glab`-csonk (`tests/tools/glab`) önálló próbája ────────────────────────

def _glab_stub(ctx):
    """A csonk minden alparancsa egy eldobható tárolón: a `--yes` nélküli `mr create` / `mr merge`
    megáll, az `mr list` szűr, a `GLAB_STUB_MERGE_STATUS` felülír, a jegyzet a standard bemenetről
    is jön, a commit-státusz csak GitLab-értéket fogad (`failure` → 400), a beolvasztás a távoli
    cél-ágra kerül, az ismeretlen alparancs `exit 1`, és minden hívás a naplóba megy."""
    problems = []
    root = ctx.workdir / "gl"
    root.mkdir(parents=True, exist_ok=True)
    bare = ctx.workdir / "gl.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    (root / "a.txt").write_text("a\n", encoding="utf-8")
    for args in (("init", "-q", "-b", "main"), ("add", "-A"), ("commit", "-q", "-m", "init"),
                 ("remote", "add", "origin", str(bare)), ("push", "-q", "origin", "main"),
                 ("switch", "-q", "-c", "feature/cycle-01-x")):
        git(root, *args)
    (root / "b.txt").write_text("b\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "b")
    git(root, "push", "-q", "origin", "feature/cycle-01-x")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    stub = str(ROOT / "tests" / "tools" / "glab")

    def gl(*argv, stdin=None, **extra):
        env = {k: v for k, v in os.environ.items() if not k.startswith("GLAB_STUB")}
        env.update(GIT_ENV, **extra)
        return subprocess.run([stub, *argv], cwd=root, capture_output=True, text=True, env=env, input=stdin)

    def want(r, code, label, needle=None):
        if r.returncode != code:
            problems.append(f"{label}: rc={r.returncode} (várt {code}) — {(r.stdout + r.stderr)[-200:]}")
        elif needle and needle not in r.stdout + r.stderr:
            problems.append(f"{label}: a kimenetben nincs {needle!r} — {(r.stdout + r.stderr)[-200:]}")

    want(gl("auth", "status"), 0, "auth status")
    want(gl("auth", "status", GLAB_STUB_AUTH="fail"), 1, "auth status, nincs belépés", "No token found")
    mr = ("mr", "create", "--source-branch", "feature/cycle-01-x", "--target-branch", "main",
          "--title", "cycle-01: x", "--description", "leírás")
    want(gl(*mr), 1, "mr create --yes nélkül", "would prompt")
    want(gl(*mr, "--yes"), 0, "mr create", "/-/merge_requests/1")
    r = gl("mr", "list", "--source-branch", "feature/cycle-01-x", "--target-branch", "main", "--all", "-F", "json")
    want(r, 0, "mr list")
    items = json.loads(r.stdout or "[]") if r.returncode == 0 else []
    if [m.get("iid") for m in items] != [1] or items[0].get("source_project_id") != items[0].get("project_id"):
        problems.append(f"mr list: várt egy MR (iid 1, saját projektből) — {items}")
    r = gl("mr", "list", "--source-branch", "mas-ag", "-F", "json")
    if r.returncode != 0 or json.loads(r.stdout or "null") != []:
        problems.append(f"mr list szűrés: várt üres lista — {r.stdout[-200:]}")
    r = gl("mr", "view", "feature/cycle-01-x", "-F", "json")
    view = json.loads(r.stdout) if r.returncode == 0 else {}
    if (view.get("state"), view.get("detailed_merge_status"), view.get("target_branch")) != ("opened", "mergeable", "main"):
        problems.append(f"mr view: {view}")
    r = gl("mr", "view", "1", "--output", "json", GLAB_STUB_MERGE_STATUS="not_approved")
    if r.returncode != 0 or json.loads(r.stdout).get("detailed_merge_status") != "not_approved":
        problems.append(f"mr view GLAB_STUB_MERGE_STATUS: {r.stdout[-200:]}")
    # a REST MR-objektum (a `09b` ebből dönt): a `merge_status` itt áll; a 15.6 előtti GitLabon
    # (`GLAB_STUB_GITLAB=14`, mérve a 14.3-on) nincs `detailed_merge_status`, a `mr view` üresen adja
    r = gl("api", "projects/:id/merge_requests/1")
    rest = json.loads(r.stdout) if r.returncode == 0 else {}
    if (rest.get("merge_status"), rest.get("detailed_merge_status"), rest.get("has_conflicts")) != \
            ("can_be_merged", "mergeable", False):
        problems.append(f"api merge_requests/1: {rest}")
    r = gl("api", "projects/:id/merge_requests/1", GLAB_STUB_GITLAB="14")
    rest = json.loads(r.stdout) if r.returncode == 0 else {}
    if "detailed_merge_status" in rest or rest.get("merge_status") != "can_be_merged":
        problems.append(f"api merge_requests/1, GitLab 14: {rest}")
    r = gl("mr", "view", "1", "-F", "json", GLAB_STUB_GITLAB="14")
    if r.returncode != 0 or json.loads(r.stdout).get("detailed_merge_status") != "" or \
            "merge_status" in json.loads(r.stdout):
        problems.append(f"mr view, GitLab 14: {r.stdout[-200:]}")
    want(gl("api", "projects/:id/merge_requests/99"), 1, "api merge_requests/99", "404")
    want(gl("mr", "note", "create", "1", stdin="a komment szövege\n"), 0, "mr note (stdin)")
    want(gl("mr", "note", "1", "-m", "rövid"), 0, "mr note -m")
    want(gl("api", "--method", "POST", f"projects/:id/statuses/{head}", "-f", "state=failure",
            "-f", "name=alespec/review-and-test-runner"), 1, "status failure", "400 Bad Request")
    want(gl("api", "--method", "POST", f"projects/:id/statuses/{head}", "-f", "state=success",
            "-f", "name=alespec/review-and-test-runner", "-f", "target_url=https://x/1",
            "-f", "description=zöld"), 0, "status success")
    r = gl("api", f"projects/:id/repository/commits/{head}/statuses")
    sts = json.loads(r.stdout) if r.returncode == 0 else []
    if [(s.get("name"), s.get("status")) for s in sts] != [("alespec/review-and-test-runner", "success")]:
        problems.append(f"api statuses GET: {sts}")
    want(gl("mr", "merge", "1", "--squash"), 1, "mr merge --yes nélkül", "would prompt")
    want(gl("mr", "merge", "1", "--yes", "--squash", "--auto-merge=false"), 0, "mr merge", "Merged !1")
    files = subprocess.run(["git", "ls-tree", "--name-only", "main"], cwd=bare, capture_output=True,
                           text=True).stdout.split()
    if "b.txt" not in files:
        problems.append(f"mr merge: a távoli main-en nincs b.txt — {files}")
    want(gl("mr", "merge", "1", "--yes"), 1, "mr merge másodszor", "no open merge request")
    want(gl("issue", "list"), 1, "ismeretlen alparancs", "unsupported")
    st = json.loads(Path(str(bare) + ".glab-stub.json").read_text())
    if st["mrs"][0]["state"] != "merged" or \
            [n["body"] for n in st["notes"] if not n.get("system")] != ["a komment szövege\n", "rövid"]:
        problems.append(f"az állapot: {st['mrs']} {st['notes']}")
    log = Path(str(bare) + ".glab-stub.log").read_text()
    if "mr merge 1 --yes --squash --auto-merge=false" not in log or "auth status" not in log:
        problems.append(f"a napló: {log[-300:]}")
    return done(ctx, problems)


# ── a CI-belépők GitLab-ága (a `glab`-csonkkal) ───────────────────────────────

GLAB_STUB = ROOT / "tests" / "tools"


def _ci_env(path, **extra):
    """A futtató titkai és a szolgáltató-jelzői nélküli környezet (a GitLab-futtató változóit is
    kivéve), a megadott `PATH`-szal."""
    drop = ("SONAR_", "AS_", "GH_STUB", "GLAB_STUB", "CI_", "GITLAB_", "GITHUB_", "TF_BUILD", "GH_TOKEN")
    env = {k: v for k, v in os.environ.items() if not k.startswith(drop)}
    env.update(GIT_ENV, PATH=path, **extra)
    return env


def _glab(root, path, *argv):
    return subprocess.run([str(GLAB_STUB / "glab"), *argv], cwd=root, capture_output=True, text=True,
                          env=dict(os.environ, **GIT_ENV, PATH=path))


def _gl_setup(ctx, problems, name, install_args=()):
    """A GitLab-esetek közös projektje: a központosított telepítés, a `glab`- és a `gh`-csonk a
    `PATH` elején, egy nyitott MR a `feature/cycle-01-x` → `main` irányban. (gyökér, PATH, a
    csonk állapot- és naplófájlja)."""
    conv = _ce_conv("none — a felhasználó utasítása, 2026-10-14", "none") + MS.format(
        provider="GitLab", merge="merge commit")
    root, path = _ce_setup(ctx, problems, name, conv, "none", install_args=install_args)
    path = f"{GLAB_STUB}{os.pathsep}{path}"
    r = _glab(root, path, "mr", "create", "--source-branch", "feature/cycle-01-x", "--target-branch", "main",
              "--title", "cycle-01: x", "--description", "d", "--yes")
    if r.returncode != 0:
        problems.append(f"a csonk előkészítése bukott: mr create — {r.stderr[-200:]}")
    bare = ctx.workdir / f"{name}.git"
    return root, path, Path(str(bare) + ".glab-stub.json"), Path(str(bare) + ".glab-stub.log")


def _cst_gitlab_post(ctx):
    """A `ci-status.sh` GitLab-ága: a pipa a `glab api`-n át a SHA-ra kerül a közös névvel, a
    `failure` GitLabon `failed`, a `--query` visszaképezi (`failure`), a `--only-if-missing` nem
    írja felül; a szolgáltató a `GITLAB_CI`-ből és a bedrótozott `CI_PROVIDER`-ből is felismerve,
    a futás URL-je a `CI_PIPELINE_URL`."""
    problems = []
    root, path, state, _log = _gl_setup(ctx, problems, "cst-gl")
    head = git(root, "rev-parse", "HEAD").stdout.strip()

    def run(*args, **extra):
        return ctx.run(["bash", str(root / ".ci" / "ci-status.sh"), *args], cwd=root,
                       env=_ci_env(path, GITLAB_TOKEN="t0", **extra), stdin_devnull=True, timeout=120)

    expect(run("failure", "--sha", head, AS_PROVIDER="gitlab"), 0, "(gitlab)", problems=problems,
           label="failure kiírás")
    r = run("--query", "--sha", head, AS_PROVIDER="gitlab")
    expect(r, 0, problems=problems, label="--query")
    if (r.stdout or "").strip() != "failure":
        problems.append(f"--query: várt `failure` — {(r.stdout or '').strip()!r}")
    expect(run("success", "--sha", head, "--only-if-missing", AS_PROVIDER="gitlab"), 0, "--only-if-missing",
           problems=problems, label="--only-if-missing")
    expect(run("success", "--sha", head, GITLAB_CI="true", CI_PIPELINE_URL="https://gl.example/p/1"), 0,
           "(gitlab)", problems=problems, label="GITLAB_CI")
    st = json.loads(state.read_text())["statuses"].get(head, [])
    got = [(s["name"], s["status"], s.get("target_url")) for s in st]
    want = [("alespec/review-and-test-runner", "success", "https://gl.example/p/1"),
            ("alespec/review-and-test-runner", "failed", None)]
    if got != want:
        problems.append(f"a csonk státuszai: {got} (várt {want})")
    # a telepítéskor bedrótozott CI_PROVIDER — futtató-jelző és AS_PROVIDER nélkül
    ci = root / ".ci" / "ci-status.sh"
    ci.write_text(ci.read_text(encoding="utf-8").replace('CI_PROVIDER=""', 'CI_PROVIDER="gitlab"', 1),
                  encoding="utf-8")
    expect(run("--query", "--sha", head), 0, "success", problems=problems, label="bedrótozott CI_PROVIDER")
    return done(ctx, problems)


def _cst_gitlab_token(ctx):
    """A `ci-status.sh` GitLab-ágának előfeltételei: `glab` nélkül és token nélkül (a `glab`
    sincs bejelentkezve) `exit 2`, a hiány megnevezve; token nélkül, de bejelentkezett `glab`-bal
    (a fejlesztő gépe) kint a pipa."""
    problems = []
    root, path, _state, _log = _gl_setup(ctx, problems, "cst-gl-tok")
    head = git(root, "rev-parse", "HEAD").stdout.strip()

    # a `bash` abszolút úttal: a `glab` nélküli PATH a `glab` mappáját (gyakran a `/usr/bin`-t)
    # egészében kiveszi, a `bash` ott sem tűnhet el
    bash = shutil.which("bash") or "bash"

    def run(p, **extra):
        return ctx.run([bash, str(root / ".ci" / "ci-status.sh"), "success", "--sha", head], cwd=root,
                       env=_ci_env(p, AS_PROVIDER="gitlab", **extra), stdin_devnull=True, timeout=120)

    # a gépen lévő valódi `glab` is kimarad — csak így mérhető a hiánya
    no_glab = os.pathsep.join(d for d in path.split(os.pathsep) if d and not (Path(d) / "glab").exists())
    expect(run(no_glab, GITLAB_TOKEN="t0"), 2, "a `glab` CLI nem található", problems=problems, label="glab nélkül")
    expect(run(path, GLAB_STUB_AUTH="fail"), 2, "GITLAB_TOKEN nincs beállítva", "write_repository",
           problems=problems, label="token nélkül")
    expect(run(path), 0, "(gitlab)", problems=problems, label="helyi bejelentkezéssel")
    return done(ctx, problems)


def _ci_gitlab_no_merge(ctx):
    """A `no-merge` GitLab-párja: a head SHA-n kint lévő zöld pipa mellett a CE9 `exit 0`-val zár
    a „beolvasztás a PR-en az emberé” sorral — a CI-ben (`GITLAB_TOKEN`) és a `--local` körben (a
    helyi `glab` bejelentkezéssel, token nélkül) —, a csonk naplójában nincs `mr merge`, az MR
    nyitva marad."""
    problems = []
    root, path, state, log_file = _gl_setup(ctx, problems, "ci-gl")
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    r = _glab(root, path, "api", "--method", "POST", f"projects/:id/statuses/{head}", "-f", "state=success",
              "-f", "name=alespec/review-and-test-runner")
    if r.returncode != 0:
        problems.append(f"a csonk előkészítése bukott: api — {r.stderr[-200:]}")

    def run(*args, **extra):
        env = _ci_env(path, AS_HEAD_REF="feature/cycle-01-x", AS_BASE_REF="main", AS_PROVIDER="gitlab",
                      ANTHROPIC_API_KEY="t0", **extra)
        return ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), *args], cwd=root, env=env,
                       stdin_devnull=True, timeout=300)

    for label, args, extra, needle in (
            ("CI", (), {"GITLAB_TOKEN": "t0"}, "GITLAB_TOKEN"),
            ("--local", ("--local",), {"GLAB_STUB_MERGE_STATUS": "not_approved"}, "glab auth status")):
        r = run(*args, **extra)
        expect(r, 0, "CE9", "a beolvasztás a PR-en az emberé", needle, problems=problems, label=label)
        log = log_file.read_text() if log_file.exists() else ""
        if re.search(r"^mr merge\b", log, re.M):
            problems.append(f"{label}: `glab mr merge` a csonk naplójában — {log[-300:]}")
        mrs = json.loads(state.read_text())["mrs"]
        if not mrs or any(m.get("state") != "opened" for m in mrs):
            problems.append(f"{label}: az MR nem `opened` — {mrs}")
    return done(ctx, problems)


def _ci_gitlab_mr_comment(ctx):
    """Az MR-keresés és az MR-komment (a script függvényei a `main` nélkül betöltve, a
    `pr-round.py` csonkkal): `AS_PR_ID` nélkül a `glab mr list` a nyitott MR-t választja egy
    korábbi, beolvasztott elé; a komment a komment-fájl tartalmával kerül ki
    (`glab mr note create`); forkból nyitott MR-en nem megy ki, a szövege a naplóba."""
    problems = []
    root, path, state, _log = _gl_setup(ctx, problems, "ci-gl-note")
    # egy korábbi, beolvasztott MR ugyanerről az ágról — a nyitott az újabb (iid 2)
    st = json.loads(state.read_text())
    st["mrs"][0]["state"] = "merged"
    state.write_text(json.dumps(st))
    _glab(root, path, "mr", "create", "--source-branch", "feature/cycle-01-x", "--target-branch", "main",
          "--title", "cycle-01: x", "--description", "d", "--yes")
    fake = ctx.workdir / "fake-scripts"
    fake.mkdir(exist_ok=True)
    (fake / "pr-round.py").write_text(
        "import sys\nout = sys.argv[sys.argv.index('--out') + 1]\n"
        "open(out, 'w', encoding='utf-8').write('a kör összefoglalója\\n')\n", encoding="utf-8")
    script = root / ".ci" / "ci-run-review-merge.sh"
    body = script.read_text(encoding="utf-8")
    lib = ctx.workdir / "rm-lib.sh"
    lib.write_text(body[:body.rindex('main "$@"')], encoding="utf-8")
    probe = (f'source "{lib}"; SCRIPT_DIR="{fake}"; PYTHON_BIN=python3; SCRATCH="$(mktemp -d)"; '
             'PROVIDER=gitlab; HEAD_REF=feature/cycle-01-x; BASE=main; CYCLE=specs/cycle-01-x; '
             'PRE_VALIDATE_SHA=x; SKIPPED=0; FORK="$1"; echo "pr=$(resolve_pr)"; pr_comment')
    for fork in ("0", "1"):
        r = ctx.run(["bash", "-c", probe, "probe", fork], cwd=root, env=_ci_env(path, GITLAB_TOKEN="t0"),
                    stdin_devnull=True, timeout=120)
        text = (r.stdout or "") + (r.stderr or "")
        if "pr=2" not in text:
            problems.append(f"fork={fork}: az MR-keresés nem a nyitott MR-t adta — {text[-300:]}")
        notes = json.loads(state.read_text())["notes"]
        if fork == "0":
            expect(r, 0, "MR-komment a !2 merge requesten", problems=problems, label="komment")
            if [{k: n.get(k) for k in ("mr", "body")} for n in notes] != [{"mr": 2, "body": "a kör összefoglalója\n"}]:
                problems.append(f"komment: a csonk jegyzetei {notes}")
        else:
            expect(r, 0, "forkból nyitott PR", "| a kör összefoglalója", problems=problems, label="fork")
            if len(notes) != 1:
                problems.append(f"fork: új jegyzet került ki — {notes}")
    return done(ctx, problems)


def _ci_gitlab_ci_inputs(ctx):
    """A GitLab-futtató bemenetei: `AS_*` nélkül a `GITLAB_CI` és a `CI_MERGE_REQUEST_*` változók
    adják a szolgáltatót, a forrás- és a cél-ágat (a terv sora); a forrás- és a cél-projekt eltérő
    azonosítója forkos MR."""
    problems = []
    root, path, _state, _log = _gl_setup(ctx, problems, "ci-gl-in")
    base = dict(GITLAB_CI="true", GITLAB_TOKEN="t0", ANTHROPIC_API_KEY="t0", AS_PR_ID="",
                CI_MERGE_REQUEST_SOURCE_BRANCH_NAME="feature/cycle-01-x",
                CI_MERGE_REQUEST_TARGET_BRANCH_NAME="main", CI_MERGE_REQUEST_IID="1",
                CI_MERGE_REQUEST_PROJECT_ID="1001")

    def run(**extra):
        return ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), "--dry-run"], cwd=root,
                       env=_ci_env(path, **dict(base, **extra)), stdin_devnull=True, timeout=300)

    plan = "forrás-ág: feature/cycle-01-x · cél-ág: main · szolgáltató: gitlab"
    r = run(CI_MERGE_REQUEST_SOURCE_PROJECT_ID="1001")
    expect(r, 0, plan, problems=problems, label="saját projekt")
    if "forkos PR" in (r.stdout or "") + (r.stderr or ""):
        problems.append("saját projekt: forkosnak látszik")
    expect(run(CI_MERGE_REQUEST_SOURCE_PROJECT_ID="2002"), 0, plan, "forkos PR", problems=problems, label="fork")
    return done(ctx, problems)


def _ci_local_gitlab(ctx, name, target):
    """Bedrótozott `CI_PROVIDER="gitlab"` (a telepítő `--git-provider gitlab`-ja), a `gh`-csonk is
    a `PATH`-on, `AS_PROVIDER` és cél-ág nélkül: a `--local --dry-run` terve."""
    problems = []
    root, path, state, _log = _gl_setup(ctx, problems, name, install_args=("--git-provider", "gitlab"))
    if target != "main":
        st = json.loads(state.read_text())
        st["mrs"][0]["target_branch"] = target
        state.write_text(json.dumps(st))
    env = _ci_env(path, ANTHROPIC_API_KEY="t0")
    r = ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), "--local", "--dry-run"], cwd=root, env=env,
                stdin_devnull=True, timeout=300)
    gh_log = Path(str(ctx.workdir / f"{name}.git") + ".gh-stub.log")
    return problems, r, gh_log


def _ci_local_provider(ctx):
    """A `--local` szolgáltatója: bedrótozott `CI_PROVIDER="gitlab"` mellett a gépen lévő `gh` sem
    állítja GitHubra — a terv sorában `gitlab`, és a `gh`-csonkot senki nem hívta."""
    problems, r, gh_log = _ci_local_gitlab(ctx, "ci-lp", "main")
    expect(r, 0, "szolgáltató: gitlab", "glab auth status", problems=problems, label="--local")
    if gh_log.exists() and gh_log.read_text().strip():
        problems.append(f"a `gh`-csonk hívva: {gh_log.read_text()[-200:]}")
    return done(ctx, problems)


def _ci_gitlab_local_base(ctx):
    """A `--local` cél-ága GitLabon az MR-ből jön (`glab mr view … -F json` → `target_branch`),
    nem az `origin/HEAD`-ből — a `gh` a `PATH`-on van, de a feloldás sorrendje a szolgáltatóé."""
    problems, r, _gh_log = _ci_local_gitlab(ctx, "ci-lb", "release")
    expect(r, 0, "cél-ág: release · szolgáltató: gitlab", problems=problems, label="--local")
    return done(ctx, problems)


def _ci_github_compare(ctx):
    """A GitHub nem törik el: ugyanaz a `--local --dry-run` futás `CI_PROVIDER=""`-rel (szolgáltató
    nélküli telepítés) és `CI_PROVIDER="github"`-bal ugyanazt a lépés-sort adja."""
    problems = []
    outs = {}
    for label, args in (("üres", ()), ("github", ("--git-provider", "github"))):
        conv = _ce_conv("none — a felhasználó utasítása, 2026-10-14", "none") + MS.format(
            provider="GitHub", merge="merge commit")
        name = "cmp-" + ("e" if not args else "g")
        root, path = _ce_setup(ctx, problems, name, conv, "none", install_args=args)
        path = f"{GLAB_STUB}{os.pathsep}{path}"
        subprocess.run([str(GLAB_STUB / "gh"), "pr", "create", "--base", "main", "--head", "feature/cycle-01-x",
                        "--title", "t", "--body", "b"], cwd=root, capture_output=True, text=True,
                       env=dict(os.environ, **GIT_ENV, PATH=path))
        r = ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), "--local", "--dry-run"], cwd=root,
                    env=_ci_env(path, ANTHROPIC_API_KEY="t0"), stdin_devnull=True, timeout=300)
        expect(r, 0, "szolgáltató: github", problems=problems, label=label)
        text = ((r.stdout or "") + (r.stderr or "")).replace(str(root), "<proj>").replace(name, "<n>")
        outs[label] = re.sub(r"\b[0-9a-f]{7,40}\b", "<sha>", text)
    if outs.get("üres") != outs.get("github"):
        problems.append("a két futás lépés-sora eltér: " + " | ".join(
            line for line in outs.get("github", "").splitlines() if line not in outs.get("üres", ""))[:300])
    return done(ctx, problems)


def _cis_pr_exists_provider(ctx):
    """Az `as-create-pr` kapuja (a PR megléte) a szolgáltató szerint: GitLabon a `glab`, GitHubon a
    `gh` dönt, akkor is, ha mindkét CLI a `PATH`-on van; a bedrótozott `CI_PROVIDER` is
    szolgáltató; felismerhetetlen szolgáltatónál a mai sorrend (`gh` előbb)."""
    from . import layout
    from .matrix import Combo
    problems = []
    root = project(ctx, conventions(), cycle="cycle-01-x", files={"specs/cycle-01-x/plan.md": "# Terv\n"},
                   branch="feature/cycle-01-x")
    res = layout.install(Combo("claude", "hu", "hu"), root,
                         extra_args=["--sdd-mode", "centralized", "--ci-agent", "command",
                                     "--ci-agent-command", "true {prompt}"])
    if res.returncode != 0:
        problems.append(f"a telepítés bukott — {(res.stdout + res.stderr)[-300:]}")
        return done(ctx, problems)
    bin_dir = ctx.workdir / "cli-bin"
    bin_dir.mkdir(exist_ok=True)
    for cli, code in (("gh", 1), ("glab", 0)):  # a `gh` szerint nincs PR, a `glab` szerint van MR
        f = bin_dir / cli
        f.write_text(f"#!/bin/sh\nexit {code}\n", encoding="utf-8")
        f.chmod(0o755)
    path = f"{bin_dir}{os.pathsep}{os.environ.get('PATH', '')}"

    def run(**extra):
        return ctx.run(["bash", str(root / ".ci" / "ci-run-skill.sh"), "as-create-pr", "specs/cycle-01-x"],
                       cwd=root, env=_ci_env(path, **extra), stdin_devnull=True, timeout=120)

    def check(label, ok, **extra):
        r = run(**extra)
        if (r.returncode == 0) != ok:
            problems.append(f"{label}: rc={r.returncode} (várt {'0' if ok else 'nem 0'}) — "
                            f"{((r.stdout or '') + (r.stderr or ''))[-200:]}")

    check("AS_PROVIDER=gitlab", True, AS_PROVIDER="gitlab")
    check("GITLAB_CI", True, GITLAB_CI="true")
    check("AS_PROVIDER=github", False, AS_PROVIDER="github")
    check("felismerhetetlen (a gh előbb)", False)
    ci = root / ".ci" / "ci-run-skill.sh"
    ci.write_text(ci.read_text(encoding="utf-8").replace('CI_PROVIDER=""', 'CI_PROVIDER="gitlab"', 1),
                  encoding="utf-8")
    check("bedrótozott CI_PROVIDER=gitlab", True)
    return done(ctx, problems)



# ── external-review-check — a spec és a terv külső review-ja (PR / MR) ──────────
#
# A `tests/t0-data/after-03b-hu` ciklusa (minden zárókapu zöld) eldobható tárolóban, csupasz
# távolival; a dokumentumok státusza a célfázis szerint átírva. A `gh`- és a `glab`-csonk a
# `PATH` elején; a reviewer a `GH_STUB_USER` / `GLAB_STUB_USER` (`reviewer`), a szerző a csonk
# alapfelhasználója (`alespec-test`).

ER_CYCLE = "specs/cycle-01-slugify"
ER_BRANCH = "feature/cycle-01-slugify"
ER_STATUS = {"02": ("spec.md", "Piszkozat"), "03a": ("plan.md", "Piszkozat"),
             "03b": ("plan.md", "Teszt-tervezésre kész")}


def _er_status_line(path, value):
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"^\*\*Státusz:\*\*.*$", f"**Státusz:** `{value}`", text, count=1, flags=re.MULTILINE)
    path.write_text(text, encoding="utf-8")


def _er_field_line(path, name, value):
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"^\*\*" + re.escape(name) + r":\*\*.*$", f"**{name}:** {value}", text, count=1,
                  flags=re.MULTILINE)
    path.write_text(text, encoding="utf-8")


def _er_bin(ctx):
    """Egy `PATH`, amelyben csak a `git` és a `python3` van — `gh` és `glab` nélkül."""
    b = ctx.workdir / "bin-noprov"
    b.mkdir(exist_ok=True)
    for tool in ("git", "python3"):
        src = shutil.which(tool)
        if src and not (b / tool).exists():
            (b / tool).symlink_to(src)
    return str(b)


def _er_project(ctx, provider="GitHub", phase="02", name="proj", vcs=True, folder=None):
    """(gyökér, PATH a csonkokkal) — a ciklus ága feltolva, a célfázis dokumentuma piszkozat."""
    root = ctx.workdir / name
    shutil.copytree(ROOT / "tests" / "t0-data" / "after-03b-hu", root)
    conv = root / "conventions.md"
    text = conv.read_text(encoding="utf-8")
    text = re.sub(r"^- \*\*Szolgáltató:\*\*.*$", f"- **Szolgáltató:** {provider}", text, count=1, flags=re.MULTILINE)
    if not vcs:
        text = re.sub(r"^- \*\*Verziókezelő:\*\*.*$",
                      "- **Verziókezelő:** NINCS verziókezelő (se GIT, se más), és nem is lesz.", text, count=1,
                      flags=re.MULTILINE)
    conv.write_text(text, encoding="utf-8")
    cyc = root / ER_CYCLE
    if folder:
        cyc.rename(root / "specs" / folder)
        cyc = root / "specs" / folder
    if phase in ("03a", "03b"):
        _er_status_line(cyc / ER_STATUS[phase][0], ER_STATUS[phase][1])
    path = f"{ROOT / 'tests' / 'tools'}{os.pathsep}{os.environ.get('PATH', '')}"
    if not vcs:
        return root, path
    bare = ctx.workdir / f"{name}.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    for args in (("init", "-q", "-b", "main"), ("add", "-A"), ("commit", "-q", "-m", "init"),
                 ("remote", "add", "origin", str(bare)), ("push", "-q", "origin", "main"),
                 ("switch", "-q", "-c", ER_BRANCH if not folder else f"feature/{folder}")):
        git(root, *args)
    if phase == "02":
        _er_status_line(cyc / "spec.md", "Piszkozat")
        git(root, "commit", "-q", "-am", "cycle-01: 02 piszkozat")
    git(root, "push", "-q", "origin", "HEAD")
    return root, path


def _er_tool(root, path, provider, *argv, who=None):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("GH_STUB", "GLAB_STUB"))}
    env.update(GIT_ENV, PATH=path)
    if who:
        env["GH_STUB_USER" if provider == "GitHub" else "GLAB_STUB_USER"] = who
    tool = "gh" if provider == "GitHub" else "glab"
    return subprocess.run([str(ROOT / "tests" / "tools" / tool), *argv], cwd=root, capture_output=True,
                          text=True, env=env)


def _er_act(root, path, provider, action, n=1, who="reviewer", body="", mode="squash"):
    gh = provider == "GitHub"
    argv = {
        "comment": (["pr", "comment", str(n), "--body", body] if gh else ["mr", "note", str(n), "-m", body]),
        "approve": (["pr", "review", str(n), "--approve"] if gh else ["mr", "approve", str(n)]),
        "request": (["pr", "review", str(n), "--request-changes", "--body", body] if gh
                    else ["mr", "note", str(n), "-m", body]),
        "merge": (["pr", "merge", str(n), f"--{mode}"] if gh
                  else ["mr", "merge", str(n), "--yes"] + (["--squash"] if mode == "squash" else [])),
        "close": (["pr", "close", str(n)] if gh else ["mr", "close", str(n)]),
    }[action]
    return _er_tool(root, path, provider, *argv, who=who)


def _er_extract(pr, phase, branch, commit, status="Várakozik", previous="—", rounds=""):
    subject = "spec" if phase == "02" else "plan"
    return (f"# Külső review — PR #{pr} ({subject})\n\n**Státusz:** {status}\n"
            f"**PR:** https://example.invalid/pr/{pr} (#{pr})\n**Tárgy:** {subject}\n**Célfázis:** {phase}\n"
            f"**Review-ág:** `{branch}`\n**Átnézésre küldött commit:** `{commit}`\n**Előző PR:** {previous}\n\n"
            "A piszkozat külső review-ja.\n" + rounds)


def _er_round(n, ids, items, state="nyitott"):
    shown = ", ".join(f"`{i}`" for i in ids)
    return (f"\n## Kör {n} — 2026-11-25\n\n**A PR állapota:** {state}\n**Feldolgozott visszajelzés:** {shown}\n\n"
            "### Kivonat\n\n- reviewer — általános — egy mondat → R01\n\n### Tételek\n\n" + items)


def _er_open_pr(ctx, root, path, provider, phase="02", pr=1, previous="—"):
    """A `create` gépies lépései: review-ág, a piszkozat commitja, push, PR, a kivonat fejléce."""
    head = git(root, "symbolic-ref", "--short", "HEAD").stdout.strip()
    base = re.sub(r"--review-(02|03a|03b)$", "", head)
    review = f"{base}--review-{phase}"
    if head != review:
        git(root, "switch", "-q", "-C", review)
    cyc = root / ER_CYCLE
    doc = cyc / ("spec.md" if phase == "02" else "plan.md")
    doc.write_text(doc.read_text(encoding="utf-8") + f"\nPiszkozat-mondat a review-hoz ({pr}).\n", encoding="utf-8")
    git(root, "commit", "-q", "-am", f"cycle-01: {phase}-review")
    git(root, "push", "-q", "-u", "origin", review)
    if provider == "GitHub":
        r = _er_tool(root, path, provider, "pr", "create", "--base", base, "--head", review, "--title", "review",
                     "--body", "x")
    else:
        r = _er_tool(root, path, provider, "mr", "create", "--source-branch", review, "--target-branch", base,
                     "--title", "review", "--description", "x", "--yes")
    sha = git(root, "rev-parse", "HEAD").stdout.strip()
    (cyc / "external-review").mkdir(exist_ok=True)
    name = f"pr-{pr}-{'spec' if phase == '02' else 'plan'}.md"
    (cyc / "external-review" / name).write_text(_er_extract(pr, phase, review, sha, previous=previous),
                                                encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", f"cycle-01: {phase}-review (PR #{pr})")
    git(root, "push", "-q", "origin", review)
    return r, review, base, cyc / "external-review" / name


def _er_run(ctx, root, path, *argv):
    return script(ctx, "external-review-check.py", *argv, "--cycle", ER_CYCLE, cwd=root, env={"PATH": path})


def _er_close_doc(cyc, phase):
    """A fázis lezáró fejléc-sorai (a státusz és a bélyeg) — a tartalom változatlan."""
    if phase == "02":
        _er_status_line(cyc / "spec.md", "Tervezésre kész")
        _er_field_line(cyc / "spec.md", "Kapu", "`analyze-gate-check --paths-only, --temp-only — PASS (2026-11-25)`")
    elif phase == "03a":
        _er_status_line(cyc / "plan.md", "Teszt-tervezésre kész")
        _er_field_line(cyc / "plan.md", "Kód-terv kapu", "analyze-gate-check --plan-code-only — PASS (2026-11-25)")
    else:
        _er_status_line(cyc / "plan.md", "Task írásra kész")
        _er_field_line(cyc / "plan.md", "Kapu", "analyze-gate-check --plan-only — PASS (2026-11-25)")


def _er_flow(provider, mode):
    def run(ctx):
        """A review teljes útja egy szolgáltatón: várakozás (e) → új komment (d) → a `feedback` →
        nyitott tétel (c) a review-ágon és a ciklus ágán → a javítás után várakozás (e; GitLabon a
        jóváhagyás rendszer-jegyzete sem visszajelzés) → jóváhagyva, beolvasztásra vár (e) →
        beolvasztva (a); a `can-close` tagadó ágai (a fejléc, a `HEAD` a review-ágon, a beolvasztó
        commit nincs a `HEAD` alatt, a tartalom változott, nyitott tétel) és a zöld zárás."""
        problems = []
        root, path = _er_project(ctx, provider)
        cyc = root / ER_CYCLE
        r, review, base, ext = _er_open_pr(ctx, root, path, provider)
        if r.returncode != 0:
            problems.append(f"a PR nyitása bukott: {r.stderr[-200:]}")
            return done(ctx, problems)
        expect(_er_run(ctx, root, path, "status", "--phase", "02"), 1, "a reviewerre vár", problems=problems,
               label="(e) várakozás")
        _er_act(root, path, provider, "comment", body="A DoD-01 nem eldönthető.")
        if provider == "GitHub":
            r = _er_tool(root, path, provider, "api", "repos/{owner}/{repo}/pulls/1/comments", "-f", "body=Sor szinten",
                         "-f", f"path={ER_CYCLE}/spec.md", "-F", "line=3", who="reviewer")
            if r.returncode != 0:
                problems.append(f"inline komment: {r.stderr[-200:]}")
        expect(_er_run(ctx, root, path, "status", "--phase", "02"), 1, "/as-external-review-process pr: 1",
               problems=problems, label="(d) új visszajelzés")
        r = _er_run(ctx, root, path, "feedback", "--pr", "1", "--json")
        fb = json.loads(r.stdout or "{}") if r.returncode == 0 else {}
        ids = [f["id"] for f in fb.get("feedback", [])]
        want = 2 if provider == "GitHub" else 1
        if len(ids) != want or fb.get("next_item") != "R01" or fb.get("round") != 1 or fb.get("pr_state") != "open":
            problems.append(f"feedback: várt {want} visszajelzés, R01, kör 1 — {r.stdout[-300:]} {r.stderr[-200:]}")
        ext.write_text(ext.read_text(encoding="utf-8").replace("**Státusz:** Várakozik", "**Státusz:** Változtatást kér")
                       + _er_round(1, ids, "- [ ] R01 — a DoD-01 eldönthetővé tétele (← reviewer)\n"), encoding="utf-8")
        git(root, "commit", "-q", "-am", "cycle-01: 02-review (PR #1)")
        expect(_er_run(ctx, root, path, "status", "--phase", "02"), 0, "⚠", "R01", review, problems=problems,
               label="(c) nyitott tétel a review-ágon")
        git(root, "switch", "-q", base)
        expect(_er_run(ctx, root, path, "status", "--phase", "02"), 0, f"git switch {review}", problems=problems,
               label="(c) a ciklus ágán: előbb a váltás (a kivonat a review-ágról)")
        git(root, "switch", "-q", review)
        ext.write_text(ext.read_text(encoding="utf-8").replace("**Státusz:** Változtatást kér", "**Státusz:** Várakozik")
                       .replace("- [ ] R01 — a DoD-01 eldönthetővé tétele (← reviewer)",
                                "- [x] R01 — a DoD-01 eldönthetővé tétele (← reviewer) → beépítve: spec.md DoD-01"),
                       encoding="utf-8")
        git(root, "commit", "-q", "-am", "cycle-01: 02-review (PR #1)")
        git(root, "push", "-q", "origin", review)
        r = _er_run(ctx, root, path, "status", "--phase", "02")
        expect(r, 1, "a reviewerre vár", problems=problems, label="(e) a javítás után")
        _er_act(root, path, provider, "approve")
        expect(_er_run(ctx, root, path, "status", "--phase", "02"), 1, "beolvasztásra vár", problems=problems,
               label="(e) jóváhagyva, beolvasztásra vár")
        expect(_er_run(ctx, root, path, "can-close", "--phase", "02"), 1, "`Várakozik`", problems=problems,
               label="can-close: a fejléc még nem Elfogadva")
        r = _er_act(root, path, provider, "merge", mode=mode)
        if r.returncode != 0:
            problems.append(f"merge: {r.stderr[-200:]}")
        expect(_er_run(ctx, root, path, "status", "--phase", "02"), 0, "elfogadva", f"git switch {base}",
               problems=problems, label="(a) beolvasztva és elfogadva")
        accepted = ext.read_text(encoding="utf-8").replace("**Státusz:** Várakozik", "**Státusz:** Elfogadva")
        ext.write_text(accepted, encoding="utf-8")
        expect(_er_run(ctx, root, path, "can-close", "--phase", "02"), 1, "nem a ciklus ága", problems=problems,
               label="can-close: a HEAD a review-ágon")
        git(root, "checkout", "-q", "--", ".")
        git(root, "switch", "-q", base)
        (cyc / "external-review").mkdir(exist_ok=True)
        ext.write_text(accepted, encoding="utf-8")
        expect(_er_run(ctx, root, path, "can-close", "--phase", "02"), 1, "nincs a `HEAD` alatt", problems=problems,
               label="can-close: a beolvasztó commit nincs a HEAD alatt (pull nélkül)")
        shutil.rmtree(cyc / "external-review")
        r = git(root, "pull", "-q", "--ff-only", "origin", base)
        if r.returncode != 0:
            problems.append(f"pull: {r.stderr[-200:]}")
        ext.write_text(accepted, encoding="utf-8")
        _er_close_doc(cyc, "02")
        expect(_er_run(ctx, root, path, "can-close", "--phase", "02"), 0, problems=problems,
               label=f"can-close: zöld ({mode} beolvasztás)")
        spec = cyc / "spec.md"
        good = spec.read_text(encoding="utf-8")
        spec.write_text(good + "\nEgy új, át nem nézett mondat.\n", encoding="utf-8")
        expect(_er_run(ctx, root, path, "can-close", "--phase", "02"), 1, "nem csak a fejléc", "/as-external-review-create",
               problems=problems, label="can-close: a tartalom változott a beolvasztás óta")
        spec.write_text(good, encoding="utf-8")
        ext.write_text(accepted + "- [ ] R02 — egy késői tétel\n", encoding="utf-8")
        expect(_er_run(ctx, root, path, "can-close", "--phase", "02"), 1, "R02", problems=problems,
               label="can-close: nyitott tétel elfogadott PR mellett")
        ext.write_text(accepted, encoding="utf-8")
        r = _er_run(ctx, root, path, "status", "--phase", "02")
        if r.returncode != 0 or (r.stdout + r.stderr).strip():
            problems.append(f"status lezárt review mellett: várt rc=0, kimenet nélkül — rc={r.returncode} {r.stdout[-200:]}")
        return done(ctx, problems)
    return run


def _er_self_merge(provider):
    def run(ctx):
        """A szerző saját beolvasztása jóváhagyó nélkül: (b) `exit 0` ⚠; a `can-close` nem enged
        felülbírálás nélkül, sem ki / miért nélküli felülbírálással; érvényes felülbírálással
        zöld, és a `status` kimenet nélkül."""
        problems = []
        root, path = _er_project(ctx, provider)
        cyc = root / ER_CYCLE
        r, review, base, ext = _er_open_pr(ctx, root, path, provider)
        _er_act(root, path, provider, "merge", who=None)
        expect(_er_run(ctx, root, path, "status", "--phase", "02"), 0, "⚠", "csak a szerzője", problems=problems,
               label="(b) a szerző saját beolvasztása")
        git(root, "switch", "-q", base)
        git(root, "pull", "-q", "--ff-only", "origin", base)
        _er_close_doc(cyc, "02")
        text = ext.read_text(encoding="utf-8")
        ext.write_text(text.replace("**Státusz:** Várakozik", "**Státusz:** Elfogadva"), encoding="utf-8")
        expect(_er_run(ctx, root, path, "can-close", "--phase", "02"), 1, "nincs elfogadva", problems=problems,
               label="can-close: Elfogadva fejléc, de a szerző olvasztotta be")
        ext.write_text(text.replace("**Státusz:** Várakozik", "**Státusz:** Elfogadva — felülbírálva"), encoding="utf-8")
        expect(_er_run(ctx, root, path, "can-close", "--phase", "02"), 1, "ki és miért", problems=problems,
               label="can-close: felülbírálás ki / miért nélkül")
        ext.write_text(text.replace("**Státusz:** Várakozik",
                                    "**Státusz:** Elfogadva — felülbírálva: Kiss Anna, a reviewer szabadságon, "
                                    "szóban jóváhagyta"), encoding="utf-8")
        expect(_er_run(ctx, root, path, "can-close", "--phase", "02"), 0, problems=problems,
               label="can-close: érvényes felülbírálás")
        r = _er_run(ctx, root, path, "status", "--phase", "02")
        if r.returncode != 0 or (r.stdout + r.stderr).strip():
            problems.append(f"status felülbírálás után: várt rc=0, kimenet nélkül — {r.returncode} {r.stdout[-200:]}")
        return done(ctx, problems)
    return run


def _er_rejected(provider):
    def run(ctx):
        """A beolvasztás nélkül lezárt PR: (b′) a `process` parancsa; `Elutasítva` + nyitott tétel →
        (c); minden tétel lezárva → (d′) a `create` parancsa; a `can-create` enged (az előző PR-rel),
        de nem, ha az elutasított kivonatban nyitott tétel áll; új PR ugyanarról a review-ágról,
        elfogadva → a `can-close` két kivonat-fájl mellett (`Elutasítva` + `Elfogadva`) zöld."""
        problems = []
        root, path = _er_project(ctx, provider)
        cyc = root / ER_CYCLE
        r, review, base, ext = _er_open_pr(ctx, root, path, provider)
        _er_act(root, path, provider, "comment", body="Ez így nem jó, újra kell gondolni.")
        _er_act(root, path, provider, "close")
        expect(_er_run(ctx, root, path, "status", "--phase", "02"), 1, "beolvasztás nélkül lezárva",
               "/as-external-review-process pr: 1", problems=problems, label="(b′) lezárva beolvasztás nélkül")
        fb = json.loads(_er_run(ctx, root, path, "feedback", "--pr", "1", "--json").stdout or "{}")
        ids = [f["id"] for f in fb.get("feedback", [])]
        if fb.get("pr_state") != "closed" or len(ids) != 1:
            problems.append(f"feedback lezárt PR-en: {fb}")
        base_text = ext.read_text(encoding="utf-8").replace("**Státusz:** Várakozik", "**Státusz:** Elutasítva")
        ext.write_text(base_text + _er_round(1, ids, "- [ ] R01 — átgondolni (← reviewer)\n",
                                             state="lezárva beolvasztás nélkül"), encoding="utf-8")
        expect(_er_run(ctx, root, path, "status", "--phase", "02"), 0, "⚠", "R01", problems=problems,
               label="(c) elutasítva, nyitott tétellel")
        expect(_er_run(ctx, root, path, "can-create"), 1, "R01", problems=problems,
               label="can-create: nyitott tétel az elutasított kivonatban")
        ext.write_text(base_text + _er_round(1, ids, "- [x] R01 — átgondolni (← reviewer) → beépítve: spec.md\n",
                                             state="lezárva beolvasztás nélkül"), encoding="utf-8")
        git(root, "commit", "-q", "-am", "cycle-01: 02-review (PR #1)")
        expect(_er_run(ctx, root, path, "status", "--phase", "02"), 1, "/as-external-review-create",
               "/as-add-cycles elvetés: NN", problems=problems, label="(d′) elutasítva, minden tétel lezárva")
        r = _er_run(ctx, root, path, "can-create", "--json")
        data = json.loads(r.stdout or "{}") if r.stdout.strip().startswith("{") else {}
        if r.returncode != 0 or data.get("phase") != "02" or (data.get("previous") or {}).get("file") != "pr-1-spec.md" \
                or not data.get("on_review_branch"):
            problems.append(f"can-create elutasítás után: {r.returncode} {r.stdout[-300:]} {r.stderr[-200:]}")
        r, _, _, ext2 = _er_open_pr(ctx, root, path, provider, pr=2, previous="`pr-1-spec.md` (Elutasítva)")
        _er_act(root, path, provider, "approve", n=2)
        _er_act(root, path, provider, "merge", n=2, mode="merge" if provider == "GitHub" else "squash")
        git(root, "switch", "-q", base)
        git(root, "pull", "-q", "--ff-only", "origin", base)
        ext2.write_text(ext2.read_text(encoding="utf-8").replace("**Státusz:** Várakozik", "**Státusz:** Elfogadva"),
                        encoding="utf-8")
        _er_close_doc(cyc, "02")
        expect(_er_run(ctx, root, path, "can-close", "--phase", "02"), 0, problems=problems,
               label="can-close: Elutasítva + Elfogadva kivonat")
        return done(ctx, problems)
    return run


def _er_can_create(ctx):
    """A `can-create` elutasításai (quick-flow, Bitbucket, Lokális, No-VCS, nyitott kérdés, bukó
    zárókapu, nyitott review, készre állított terv, elágazott távoli ciklus-ág) és a célfázis
    (`02`, `03a`, `03b`)."""
    problems = []

    def cc(root, path, *extra, cycle=ER_CYCLE):
        return script(ctx, "external-review-check.py", "can-create", "--cycle", cycle, "--json", *extra, cwd=root,
                      env={"PATH": path})

    def phase_of(r):
        try:
            return json.loads(r.stdout).get("phase") if r.returncode == 0 else None
        except ValueError:
            return None

    for phase, prov in (("02", "GitHub"), ("03a", "GitLab"), ("03b", "GitHub")):
        root, path = _er_project(ctx, prov, phase, name=f"p{phase}")
        r = cc(root, path)
        if phase_of(r) != phase:
            problems.append(f"célfázis {phase}: {r.returncode} {r.stdout[-300:]} {r.stderr[-200:]}")
    root, path = _er_project(ctx, "GitHub", "03b", name="pdone")
    _er_status_line(root / ER_CYCLE / "plan.md", "Task írásra kész")
    expect(cc(root, path), 1, "készre állítva", problems=problems, label="készre állított terv")
    root, path = _er_project(ctx, "GitHub", "02", name="pqf", folder="cycle-01_quick-flow_slugify")
    expect(cc(root, path, cycle="specs/cycle-01_quick-flow_slugify"), 1, "quick-flow", problems=problems,
           label="quick-flow ciklus")
    for prov, needle in (("Bitbucket Cloud", "Bitbucket Cloud"), ("Lokális (nincs PR)", "Lokális")):
        root, path = _er_project(ctx, prov, "02", name="pv" + prov[:3])
        expect(cc(root, path), 1, needle, problems=problems, label=f"szolgáltató: {prov}")
    root, path = _er_project(ctx, "GitHub", "02", name="pnovcs", vcs=False)
    expect(cc(root, path), 1, "verziókezelő", problems=problems, label="No-VCS")
    root, path = _er_project(ctx, "GitHub", "02", name="pq")
    q = root / ER_CYCLE / "spec-questions.md"
    q.write_text(q.read_text(encoding="utf-8") + "\n- [ ] K09 — Nyitott kérdés? — Miért számít: x\n", encoding="utf-8")
    expect(cc(root, path), 1, "K09", problems=problems, label="nyitott kérdés")
    q.write_text(q.read_text(encoding="utf-8").replace("- [ ] K09", "- [x] K09"), encoding="utf-8")
    spec = root / ER_CYCLE / "spec.md"
    good = spec.read_text(encoding="utf-8")
    spec.write_text(re.sub(r"^## Ideiglenes szerkezetek.*?(?=^## )", "", good, flags=re.MULTILINE | re.DOTALL),
                    encoding="utf-8")
    expect(cc(root, path), 1, "--temp-only", problems=problems, label="bukó zárókapu")
    spec.write_text(good, encoding="utf-8")
    ext = root / ER_CYCLE / "external-review"
    ext.mkdir()
    (ext / "pr-4-spec.md").write_text(_er_extract(4, "02", f"{ER_BRANCH}--review-02", "abc"), encoding="utf-8")
    expect(cc(root, path), 1, "már van nyitott", "pr: 4", problems=problems, label="nyitott review")
    shutil.rmtree(ext)
    other = ctx.workdir / "other"
    git(ctx.workdir, "clone", "-q", "-b", ER_BRANCH, str(ctx.workdir / "pq.git"), str(other))
    (other / "x.txt").write_text("x\n", encoding="utf-8")
    git(other, "add", "-A")
    git(other, "commit", "-q", "-m", "x")
    git(other, "push", "-q", "origin", ER_BRANCH)
    (root / "y.txt").write_text("y\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "y")
    expect(cc(root, path), 1, "elágazott", problems=problems, label="elágazott távoli ciklus-ág")
    return done(ctx, problems)


def _er_no_provider(ctx):
    """Kivonat-fájl nélkül, `gh` / `glab` nélküli `PATH`-szal a `status` és a `can-close` `exit 0`,
    kimenet nélkül; egy `Elfogadva` `02`-kivonat mellett a `--phase 03a` is; nyitott review mellett
    a szolgáltató hiánya `exit 2`; idegen PR (`--pr 99`) `exit 2`."""
    problems = []
    root, _ = _er_project(ctx, "GitHub", "02")
    bare_path = _er_bin(ctx)
    for argv in (("status", "--phase", "02"), ("can-close", "--phase", "02"), ("status", "--phase", "03a")):
        r = _er_run(ctx, root, bare_path, *argv)
        if r.returncode != 0 or (r.stdout + r.stderr).strip():
            problems.append(f"{' '.join(argv)} kivonat nélkül: rc={r.returncode} {r.stdout[-200:]} {r.stderr[-200:]}")
    ext = root / ER_CYCLE / "external-review"
    ext.mkdir()
    (ext / "pr-1-spec.md").write_text(_er_extract(1, "02", f"{ER_BRANCH}--review-02", "abc", status="Elfogadva"),
                                      encoding="utf-8")
    r = _er_run(ctx, root, bare_path, "status", "--phase", "03a")
    if r.returncode != 0 or (r.stdout + r.stderr).strip():
        problems.append(f"status --phase 03a egy Elfogadva 02-kivonat mellett: {r.returncode} {r.stdout[-200:]}")
    (ext / "pr-2-spec.md").write_text(_er_extract(2, "02", f"{ER_BRANCH}--review-02", "abc"), encoding="utf-8")
    expect(_er_run(ctx, root, bare_path, "status", "--phase", "02"), 2, "`gh`", problems=problems,
           label="nyitott review, gh nélkül")
    expect(_er_run(ctx, root, bare_path, "status", "--pr", "99"), 2, "#99", problems=problems, label="idegen PR")
    return done(ctx, problems)


def _er_phase_03a(ctx):
    """A `03a` review-ja (GitLab, squash): a `can-close` a `Kód-terv kapu` és a státusz sorát
    engedi, a `Kapu` (a `03b` bélyege) sort nem."""
    problems = []
    root, path = _er_project(ctx, "GitLab", "03a")
    git(root, "commit", "-q", "-am", "cycle-01: 03a piszkozat")
    git(root, "push", "-q", "origin", "HEAD")
    cyc = root / ER_CYCLE
    r, review, base, ext = _er_open_pr(ctx, root, path, "GitLab", phase="03a")
    expect(_er_run(ctx, root, path, "status", "--phase", "02"), 0, problems=problems,
           label="a 03a-review a 02 belépőjét nem érinti")
    _er_act(root, path, "GitLab", "approve")
    _er_act(root, path, "GitLab", "merge", mode="squash")
    git(root, "switch", "-q", base)
    git(root, "pull", "-q", "--ff-only", "origin", base)
    ext.write_text(ext.read_text(encoding="utf-8").replace("**Státusz:** Várakozik", "**Státusz:** Elfogadva"),
                   encoding="utf-8")
    _er_close_doc(cyc, "03a")
    expect(_er_run(ctx, root, path, "can-close", "--phase", "03a"), 0, problems=problems,
           label="can-close 03a: státusz + Kód-terv kapu")
    _er_field_line(cyc / "plan.md", "Kapu", "analyze-gate-check --plan-only — PASS (2026-11-25)")
    expect(_er_run(ctx, root, path, "can-close", "--phase", "03a"), 1, "nem csak a fejléc", problems=problems,
           label="can-close 03a: a Kapu sor változott")
    return done(ctx, problems)


def _gh_stub_review(ctx):
    """A `gh`-csonk review-útja: a `GH_STUB_USER` szerzője és reviewere, a `pr view --json` új
    mezői, a `pr review` (a szerző nem hagyhatja jóvá a sajátját), a `pr close`, az inline
    komment (`api …/pulls/<n>/comments`), és az ismeretlen `api` út `exit 1`."""
    problems = []
    root, path = _er_project(ctx, "GitHub")
    r, review, base, _ = _er_open_pr(ctx, root, path, "GitHub")
    view = lambda: json.loads(_er_tool(root, path, "GitHub", "pr", "view", "1", "--json",  # noqa: E731
                                       "author,mergedBy,reviews,latestReviews,comments,mergeCommit,headRefOid,state")
                              .stdout or "{}")
    v = view()
    head = git(root, "rev-parse", "HEAD").stdout.strip()
    if (v.get("author") or {}).get("login") != "alespec-test" or v.get("mergedBy") or v.get("headRefOid") != head:
        problems.append(f"pr view nyitott PR: {v}")
    r = _er_act(root, path, "GitHub", "approve", who=None)
    if r.returncode == 0:
        problems.append("a szerző jóváhagyta a saját PR-jét")
    _er_act(root, path, "GitHub", "request", body="javíts")
    _er_act(root, path, "GitHub", "comment", body="egy komment")
    r = _er_tool(root, path, "GitHub", "api", "repos/{owner}/{repo}/pulls/1/comments", "-f", "body=b", "-f",
                 "path=a.md", "-F", "line=2", who="reviewer")
    r2 = _er_tool(root, path, "GitHub", "api", "repos/{owner}/{repo}/pulls/1/comments")
    inline = json.loads(r2.stdout or "[]") if r2.returncode == 0 else []
    if r.returncode != 0 or [(c["user"]["login"], c["path"], c["line"]) for c in inline] != [("reviewer", "a.md", 2)]:
        problems.append(f"inline komment: {r.stderr[-200:]} {inline}")
    v = view()
    if [x["state"] for x in v.get("reviews", [])] != ["CHANGES_REQUESTED"] or \
            [c["author"]["login"] for c in v.get("comments", [])] != ["reviewer"]:
        problems.append(f"pr view review / comment: {v}")
    r = _er_tool(root, path, "GitHub", "api", "repos/{owner}/{repo}/pulls/1/files")
    if r.returncode != 1 or "404" not in r.stderr:
        problems.append(f"ismeretlen api út: rc={r.returncode} {r.stderr[-200:]}")
    _er_act(root, path, "GitHub", "close")
    v = view()
    if v.get("state") != "CLOSED" or v.get("headRefOid") != head:
        problems.append(f"pr close: {v}")
    return done(ctx, problems)


def _glab_stub_review(ctx):
    """A `glab`-csonk review-útja: a szerző, a `mr approve` (a szerző nem hagyhatja jóvá; a
    jóváhagyás rendszer-jegyzetet ír), az `…/approvals`, a `…/notes` (`system` mezővel), a
    `mr close`, és a beolvasztás után a `merge_user` / `merged_by` / `merge_commit_sha`."""
    problems = []
    root, path = _er_project(ctx, "GitLab")
    _er_open_pr(ctx, root, path, "GitLab")
    api = lambda p: json.loads(_er_tool(root, path, "GitLab", "api", p).stdout or "null")  # noqa: E731
    if (api("projects/:id/merge_requests/1").get("author") or {}).get("username") != "alespec-test":
        problems.append("mr: a szerző nem alespec-test")
    if _er_act(root, path, "GitLab", "approve", who=None).returncode == 0:
        problems.append("a szerző jóváhagyta a saját MR-jét")
    _er_act(root, path, "GitLab", "comment", body="egy jegyzet")
    _er_act(root, path, "GitLab", "approve")
    appr = api("projects/:id/merge_requests/1/approvals")
    if [a["user"]["username"] for a in appr.get("approved_by", [])] != ["reviewer"]:
        problems.append(f"approvals: {appr}")
    notes = _er_tool(root, path, "GitLab", "api", "--paginate", "projects/:id/merge_requests/1/notes?per_page=100")
    notes = json.loads(notes.stdout or "[]")
    if [(n["author"]["username"], n["system"]) for n in notes] != [("reviewer", False), ("reviewer", True)]:
        problems.append(f"notes: {notes}")
    _er_act(root, path, "GitLab", "merge", mode="merge")
    mr = api("projects/:id/merge_requests/1")
    if (mr.get("state"), (mr.get("merge_user") or {}).get("username"), bool(mr.get("merge_commit_sha"))) != \
            ("merged", "reviewer", True):
        problems.append(f"merge után: {mr}")
    return done(ctx, problems)



def _pcm_external_review(provider):
    def run(ctx):
        """A `phase-commit.py` és a külső review: a review-commitok tárgya (`cycle-01: 02-review`,
        `cycle-01: 02-review (PR #1)`), amelyeket a `cycle_ids.py --commit … 02-spec` nem talál;
        `--phase external-review` a ciklus ágán `exit 1`; a `02` záró commitja nyitott review
        mellett `exit 1`, commit nélkül, a `can-close` üzenetével — érvényes `Kapu` bélyeggel és
        bélyeg nélkül is (nem a `Kapu`-őr áll meg); elfogadott review után a ciklus ágán zöld."""
        problems = []
        root, path = _er_project(ctx, provider)
        cyc = root / ER_CYCLE
        pcm = lambda *a: script(ctx, "phase-commit.py", *a, "--cycle", ER_CYCLE, cwd=root,  # noqa: E731
                                env={"PATH": path})
        expect(pcm("--phase", "external-review", "--review-of", "02"), 1, "--review-02", problems=problems,
               label="external-review a ciklus ágán")
        git(root, "switch", "-q", "-c", f"{ER_BRANCH}--review-02")
        spec = cyc / "spec.md"
        spec.write_text(spec.read_text(encoding="utf-8") + "\nPiszkozat-mondat a review-hoz.\n", encoding="utf-8")
        expect(pcm("--phase", "external-review", "--review-of", "02"), 0, "cycle-01: 02-review", problems=problems,
               label="a piszkozat commitja")
        git(root, "push", "-q", "-u", "origin", f"{ER_BRANCH}--review-02")
        if provider == "GitHub":
            _er_tool(root, path, provider, "pr", "create", "--base", ER_BRANCH, "--head", f"{ER_BRANCH}--review-02",
                     "--title", "review", "--body", "x")
        else:
            _er_tool(root, path, provider, "mr", "create", "--source-branch", f"{ER_BRANCH}--review-02",
                     "--target-branch", ER_BRANCH, "--title", "review", "--description", "x", "--yes")
        ext = cyc / "external-review" / "pr-1-spec.md"
        ext.parent.mkdir()
        ext.write_text(_er_extract(1, "02", f"{ER_BRANCH}--review-02", git(root, "rev-parse", "HEAD").stdout.strip()),
                       encoding="utf-8")
        expect(pcm("--phase", "external-review", "--review-of", "02", "--pr", "1"), 0, "cycle-01: 02-review (PR #1)",
               problems=problems, label="a kivonat-fejléc commitja")
        subjects = git(root, "log", "--format=%s", "-2").stdout.split("\n")[:2]
        if subjects != ["cycle-01: 02-review (PR #1)", "cycle-01: 02-review"]:
            problems.append(f"a review-commitok tárgya: {subjects}")
        r = script(ctx, "cycle_ids.py", "--commit", ER_CYCLE, "02-spec", cwd=root)
        if (r.stdout or "").strip():
            problems.append(f"cycle_ids --commit 02-spec egy review-commitot talált: {r.stdout.strip()}")
        git(root, "push", "-q", "origin", f"{ER_BRANCH}--review-02")
        _er_close_doc(cyc, "02")
        expect(pcm("--phase", "02"), 1, "nem `Elfogadva`", problems=problems,
               label="02 záró commit nyitott review mellett (érvényes Kapu bélyeggel)")
        _er_field_line(spec, "Kapu", "—")
        r = pcm("--phase", "02")
        expect(r, 1, "nem `Elfogadva`", problems=problems, label="02 záró commit nyitott review mellett, bélyeg nélkül")
        if "Kapu" in (r.stderr or "") and "nem `Elfogadva`" not in (r.stdout or ""):
            problems.append("bélyeg nélkül a Kapu-őr állt meg, nem a review kapuja")
        if git(root, "log", "-1", "--format=%s").stdout.strip() != "cycle-01: 02-review (PR #1)":
            problems.append("a megállás után mégis commit készült")
        git(root, "checkout", "-q", "--", ".")
        _er_act(root, path, provider, "approve")
        _er_act(root, path, provider, "merge", mode="squash")
        git(root, "switch", "-q", ER_BRANCH)
        git(root, "pull", "-q", "--ff-only", "origin", ER_BRANCH)
        ext.write_text(ext.read_text(encoding="utf-8").replace("**Státusz:** Várakozik", "**Státusz:** Elfogadva"),
                       encoding="utf-8")
        _er_close_doc(cyc, "02")
        expect(pcm("--phase", "02"), 0, "cycle-01: 02-spec", problems=problems, label="02 záró commit elfogadott review után")
        r = git(root, "show", "--name-only", "--format=", "HEAD")
        if f"{ER_CYCLE}/external-review/pr-1-spec.md" not in r.stdout:
            problems.append(f"a záró commit nem vitte a kivonatot: {r.stdout}")
        return done(ctx, problems)
    return run



def _mac_external_review(ctx):
    """A belépő terelése (`main-ahead-check.py --skill as-write-spec`) a külső review minden
    esetében: (e) várakozás → a PR URL-je (`exit 1`); (d) új visszajelzés → a `process` parancsa
    (`exit 1`); (c) nyitott tétel → bedolgozás (`exit 0` ⚠), a ciklus ágán előbb a váltás; (a)
    elfogadva, a `HEAD` a review-ágon → a váltás; elfogadva, nyitott tétellel → a tételek zárása;
    elfogadva és lezárva → a mai kimenet. Egy `Elfogadva` `02`-kivonat mellett a
    `--skill as-write-code-plan` `gh` nélküli `PATH`-szal a mai kimenetet adja."""
    problems = []
    root, path = _er_project(ctx, "GitHub")
    cyc = root / ER_CYCLE
    mac = lambda skill, p=path: script(ctx, "main-ahead-check.py", "--skill", skill, "--cycle", ER_CYCLE,  # noqa: E731
                                       cwd=root, env={"PATH": p})
    r = mac("as-write-spec")
    expect(r, 0, problems=problems, label="kivonat nélkül")
    if "külső review" in (r.stdout + r.stderr):
        problems.append(f"kivonat nélkül is terelt: {r.stdout[-200:]}")
    r0, review, base, ext = _er_open_pr(ctx, root, path, "GitHub")
    expect(mac("as-write-spec"), 1, "a reviewerre vár", "https://example.invalid/pr/1", problems=problems,
           label="(e) várakozás")
    _er_act(root, path, "GitHub", "comment", body="Kérdés a DoD-hoz.")
    expect(mac("as-write-spec"), 1, "/as-external-review-process pr: 1", problems=problems, label="(d) új visszajelzés")
    fb = json.loads(_er_run(ctx, root, path, "feedback", "--pr", "1", "--json").stdout or "{}")
    ids = [f["id"] for f in fb.get("feedback", [])]
    ext.write_text(ext.read_text(encoding="utf-8").replace("**Státusz:** Várakozik", "**Státusz:** Változtatást kér")
                   + _er_round(1, ids, "- [ ] R01 — pontosítás (← reviewer)\n"), encoding="utf-8")
    git(root, "commit", "-q", "-am", "cycle-01: 02-review (PR #1)")
    git(root, "push", "-q", "origin", review)
    expect(mac("as-write-spec"), 0, "⚠", "R01", problems=problems, label="(c) nyitott tétel a review-ágon")
    git(root, "switch", "-q", base)
    expect(mac("as-write-spec"), 0, f"git switch {review}", problems=problems, label="(c) a ciklus ágán")
    git(root, "switch", "-q", review)
    _er_act(root, path, "GitHub", "approve")
    _er_act(root, path, "GitHub", "merge", mode="squash")
    expect(mac("as-write-spec"), 0, f"git switch {base}", "R01", "elvetve", problems=problems,
           label="(a) elfogadva, a HEAD a review-ágon, nyitott tétellel")
    git(root, "switch", "-q", base)
    git(root, "pull", "-q", "--ff-only", "origin", base)
    ext.write_text(ext.read_text(encoding="utf-8").replace("**Státusz:** Változtatást kér", "**Státusz:** Elfogadva")
                   .replace("- [ ] R01 — pontosítás (← reviewer)",
                            "- [x] R01 — pontosítás (← reviewer) → elvetve: a PR javítás nélkül elfogadva"),
                   encoding="utf-8")
    r = mac("as-write-spec")
    expect(r, 0, problems=problems, label="elfogadva és lezárva")
    if "külső review" in (r.stdout + r.stderr):
        problems.append(f"a lezárt review után is terelt: {r.stdout[-200:]}")
    r = mac("as-write-code-plan", _er_bin(ctx))
    expect(r, 0, problems=problems, label="Elfogadva 02-kivonat, 03a belépő, gh nélkül")
    if "külső review" in (r.stdout + r.stderr) or "`gh`" in (r.stdout + r.stderr):
        problems.append(f"a 03a belépője a 02 review-ját nézte: {r.stdout[-200:]}")
    return done(ctx, problems)


def _mac_external_review_rejected(ctx):
    """A belépő a lezárt PR-nél: (b′) beolvasztás nélkül lezárva → a `process` parancsa;
    `Elutasítva`, minden tétel lezárva (d′) → a `create` parancsa és a ciklus elvetése; a szerző
    saját beolvasztása (b) → a felülbírálás felajánlása (`exit 0` ⚠)."""
    problems = []
    root, path = _er_project(ctx, "GitLab")
    mac = lambda: script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", "--cycle", ER_CYCLE,  # noqa: E731
                         cwd=root, env={"PATH": path})
    r0, review, base, ext = _er_open_pr(ctx, root, path, "GitLab")
    _er_act(root, path, "GitLab", "close")
    expect(mac(), 1, "/as-external-review-process pr: 1", problems=problems, label="(b′) lezárva")
    ext.write_text(ext.read_text(encoding="utf-8").replace("**Státusz:** Várakozik", "**Státusz:** Elutasítva")
                   + _er_round(1, [], "- [x] R01 — átdolgozás → beépítve: spec.md\n", state="lezárva beolvasztás nélkül"),
                   encoding="utf-8")
    expect(mac(), 1, "/as-external-review-create", "/as-add-cycles elvetés: NN", problems=problems,
           label="(d′) elutasítva")
    root2, path2 = _er_project(ctx, "GitLab", name="proj2")
    mac2 = lambda: script(ctx, "main-ahead-check.py", "--skill", "as-write-spec", "--cycle", ER_CYCLE,  # noqa: E731
                          cwd=root2, env={"PATH": path2})
    _er_open_pr(ctx, root2, path2, "GitLab")
    _er_act(root2, path2, "GitLab", "merge", who=None)
    expect(mac2(), 0, "⚠", "csak a szerzője", problems=problems, label="(b) a szerző saját beolvasztása")
    return done(ctx, problems)


def _co_review_branch(ctx):
    """`cycle-open.py --list-open --json` egy nyitott review-ág (helyi és távoli-követő) mellett
    egyetlen nyitott ciklust ad — a review-ág nincs benne."""
    problems = []
    root = ctx.workdir / "proj"
    shutil.copytree(ROOT / "tests" / "t0-data" / "after-03b-hu", root)
    bare = ctx.workdir / "proj.git"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(bare)], check=True)
    for args in (("init", "-q", "-b", "main"), ("add", "conventions.md"), ("commit", "-q", "-m", "init"),
                 ("remote", "add", "origin", str(bare)), ("push", "-q", "origin", "main"),
                 ("switch", "-q", "-c", ER_BRANCH), ("add", "-A"), ("commit", "-q", "-m", "cycle-01: 03b-test-plan"),
                 ("push", "-q", "origin", ER_BRANCH), ("switch", "-q", "-c", f"{ER_BRANCH}--review-02"),
                 ("commit", "-q", "--allow-empty", "-m", "cycle-01: 02-review"),
                 ("push", "-q", "origin", f"{ER_BRANCH}--review-02"), ("fetch", "-q", "origin")):
        git(root, *args)
    r = script(ctx, "cycle-open.py", "--list-open", "--json", cwd=root)
    try:
        data = json.loads(r.stdout)
    except ValueError:
        data = None
    rows = data.get("open", data) if isinstance(data, dict) else data
    branches = sorted(x.get("branch") for x in rows or [])
    if r.returncode != 0 or branches != [ER_BRANCH]:
        problems.append(f"--list-open: várt [{ER_BRANCH}] — rc={r.returncode} {r.stdout[-300:]} {r.stderr[-200:]}")
    return done(ctx, problems)



def _mac_review_skill_fields(ctx):
    """A két review-skill szükséges mezője a `Review and merge` szakasz (`SKILL_REQUIRED_FIELDS`):
    `PR submission: undecided` mellett a belépő `exit 1`-gyel, a `/as-project-setup
    review-and-merge` paranccsal áll meg; eldöntött mezővel továbbmegy."""
    problems = []
    root = project(ctx, conventions(pr="undecided"), cycle="cycle-01-x", branch="feature/cycle-01-x")
    for skill in ("as-external-review-create", "as-external-review-process"):
        r = script(ctx, "main-ahead-check.py", "--skill", skill, "--cycle", "specs/cycle-01-x", cwd=root)
        expect(r, 1, "/as-project-setup review-and-merge", problems=problems, label=f"{skill}, undecided")
    (root / "conventions.md").write_text(conventions(pr="yes"), encoding="utf-8")
    for skill in ("as-external-review-create", "as-external-review-process"):
        r = script(ctx, "main-ahead-check.py", "--skill", skill, "--cycle", "specs/cycle-01-x", cwd=root)
        expect(r, 0, problems=problems, label=f"{skill}, eldöntve")
    return done(ctx, problems)



REVIEW_SKIP = "nem a ciklus PR-je"


def _ci_review_setup(ctx, problems, name, provider, target_field=None):
    """A központosított projekt egy review-ággal (`feature/cycle-01-x--review-02`, feltolva), a
    csonkokkal és egy hamis `claude`-dal, amely a hívását egy jelölő-fájlba írja."""
    conv = _ce_conv("none — a felhasználó utasítása, 2026-10-14", "none") + MS.format(
        provider="GitHub" if provider == "github" else "GitLab", merge="squash")
    if target_field:
        conv = conv.replace("- **PR submission:** yes", f"- **PR submission:** yes\n- **PR target branch:** `{target_field}`")
    root, path = _ce_setup(ctx, problems, name, conv, "none",
                           install_args=() if provider == "github" else ("--git-provider", "gitlab"))
    git(root, "switch", "-q", "-c", "feature/cycle-01-x--review-02")
    (root / "specs" / "cycle-01-x" / "spec.md").write_text("# Spec\n\n**Státusz:** `Piszkozat`\n", encoding="utf-8")
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "cycle-01: 02-review")
    git(root, "push", "-q", "origin", "feature/cycle-01-x--review-02")
    fake = ctx.workdir / f"{name}-agent"
    fake.mkdir(exist_ok=True)
    marker = ctx.workdir / f"{name}-agent-called"
    (fake / "claude").write_text(f"#!/bin/sh\ntouch '{marker}'\nexit 0\n", encoding="utf-8")
    (fake / "claude").chmod(0o755)
    return root, f"{fake}{os.pathsep}{GLAB_STUB}{os.pathsep}{path}", marker


def _ci_review_run(ctx, root, path, provider, head, base, *args, secrets=True):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("SONAR_", "AS_", "GH_STUB", "GLAB_STUB",
                                                                    "CI_", "GITLAB_", "GITHUB_", "GH_TOKEN"))}
    env.update(GIT_ENV, PATH=path, AS_HEAD_REF=head, AS_BASE_REF=base, AS_PROVIDER=provider)
    if secrets:
        env.update(GH_TOKEN="t0", GITLAB_TOKEN="t0", ANTHROPIC_API_KEY="t0")
    else:
        env.pop("ANTHROPIC_API_KEY", None)
    return ctx.run(["bash", str(root / ".ci" / "ci-run-review-merge.sh"), *args], cwd=root, env=env,
                   stdin_devnull=True, timeout=300)


def _ci_review_pr_skip(ctx):
    """A spec / terv külső review-jának PR-je (`feature/cycle-01-x--review-02` → `feature/cycle-01-x`)
    GitHubon és GitLabon: a futtató token és ágens nélkül is `exit 0`-val, egy sorral kilép — a
    csonk naplójában nincs írás (komment, státusz), ágens-hívás nincs."""
    problems = []
    for provider in ("github", "gitlab"):
        root, path, marker = _ci_review_setup(ctx, problems, f"rv-{provider}", provider)
        r = _ci_review_run(ctx, root, path, provider, "feature/cycle-01-x--review-02", "feature/cycle-01-x",
                           secrets=False)
        expect(r, 0, REVIEW_SKIP, problems=problems, label=f"{provider}: review-PR")
        if marker.exists():
            problems.append(f"{provider}: az ágens elindult a review-PR-en")
        tool = "gh" if provider == "github" else "glab"
        log = Path(str(ctx.workdir / f"rv-{provider}.git") + f".{tool}-stub.log")
        text = log.read_text(encoding="utf-8") if log.is_file() else ""
        if any(w in text for w in ("comment", "note", "statuses", "merge")):
            problems.append(f"{provider}: írás a csonkon a review-PR-en — {text[-300:]}")
    return done(ctx, problems)


def _ci_setup_pr_skip(ctx):
    """A projekt-beállítás PR-je (`feature/project-setup` → `main`, ciklus nélkül): a futtató token és
    ágens nélkül is `exit 0`-val, egy sorral kilép; ágens-hívás nincs."""
    problems = []
    root, path, marker = _ci_review_setup(ctx, problems, "sp-github", "github")
    git(root, "switch", "-q", "-c", "feature/project-setup")
    (root / "conventions.md").write_text((root / "conventions.md").read_text(encoding="utf-8") + "\n", encoding="utf-8")
    git(root, "commit", "-q", "-am", "setup"); git(root, "push", "-q", "origin", "feature/project-setup")
    r = _ci_review_run(ctx, root, path, "github", "feature/project-setup", "main", secrets=False)
    expect(r, 0, "projekt-beállítás PR-je", problems=problems, label="setup-PR")
    if marker.exists():
        problems.append("az ágens elindult a beállítás PR-jén")
    return done(ctx, problems)


def _ci_review_pr_wrong_base(ctx):
    """A review-ág a fő ágra nyitva (`feature/cycle-01-x--review-02` → `main`): nincs korai kilépés,
    a futtató a teljes utat járja (a `--dry-run` terve)."""
    problems = []
    root, path, marker = _ci_review_setup(ctx, problems, "rv-wb", "github")
    r = _ci_review_run(ctx, root, path, "github", "feature/cycle-01-x--review-02", "main", "--dry-run")
    if REVIEW_SKIP in (r.stdout or "") + (r.stderr or ""):
        problems.append("a fő ágra nyitott review-PR korán kilépett")
    expect(r, 0, "DRY-RUN", problems=problems, label="review-ág → main")
    return done(ctx, problems)


def _ci_cycle_pr_bad_target(ctx):
    """Egy valódi ciklus-PR (`feature/cycle-01-x` → `main`) egy hibás `PR target branch` mező mellett
    sem lép ki korán: a felismerés a forrás- és a cél-ág párjából jön, a mezőt nem olvassa."""
    problems = []
    root, path, marker = _ci_review_setup(ctx, problems, "rv-bt", "github", target_field="feature/cycle-01-x")
    git(root, "switch", "-q", "feature/cycle-01-x")
    r = _ci_review_run(ctx, root, path, "github", "feature/cycle-01-x", "main", "--dry-run")
    if REVIEW_SKIP in (r.stdout or "") + (r.stderr or ""):
        problems.append("a ciklus-PR korán kilépett a hibás mező mellett")
    expect(r, 0, "DRY-RUN", problems=problems, label="ciklus-PR, hibás PR target branch")
    return done(ctx, problems)


def _pr1_missing_any_lang(ctx):
    """A `PR1` „nem létezik” jelzője (`hianyzik`) nyelvfüggetlen: magyar és angol `lang-keys.json`
    mellett is igaz egy hiányzó szkriptre, és hamis egy meglévő, de nem futtathatóra — a `03b`
    kapuja ezzel menti fel a terv által létrehozott szkriptet (angol telepítésben is)."""
    problems = []
    status = json.loads((ROOT / "prompts/lang/status-keys.json").read_text(encoding="utf-8"))
    for lang in ("hu", "en"):
        d = ctx.workdir / f"pr1-{lang}"
        sd = d / "scripts"
        shutil.copytree(ROOT / "prompts/scripts", sd, ignore=shutil.ignore_patterns("__pycache__"))
        sl = status.get(lang) or {}
        (sd / "lang-keys.json").write_text(json.dumps(dict({"lang": lang}, **sl), ensure_ascii=False), encoding="utf-8")
        (d / "present.sh").write_text("echo hi\n", encoding="utf-8")
        probe = ("import sys, json; sys.path.insert(0, 'scripts'); import doc_parsers as dp; "
                 "print(json.dumps([(k, m) for _s, k, m in dp._script_problems("
                 "'test/e2e/e2e-up.sh; ./present.sh')]))")
        r = subprocess.run([sys.executable, "-c", probe], cwd=d, capture_output=True, text=True, timeout=60)
        if r.returncode != 0:
            problems.append(f"{lang}: {r.stderr.strip()[-200:]}")
            continue
        kinds = [k for k, _m in json.loads(r.stdout)]
        if kinds != ["missing", "not_executable"]:
            problems.append(f"{lang}: a fajták {kinds} (várt: missing, not_executable)")
    return done(ctx, problems)


CASES = [
    ("doc-parsers/pr1-missing-any-lang", _pr1_missing_any_lang),
    ("main-ahead-check/old-format-add-cycles", _mac_old_format("as-add-cycles")),
    ("main-ahead-check/cycle-prereq", _mac_cycle_prereq),
    ("main-ahead-check/old-format-merge", _mac_old_format("as-merge")),
    ("main-ahead-check/old-format-report-bug", _mac_old_format("as-report-bug")),
    ("main-ahead-check/old-format-ci", _mac_old_format("as-write-spec", env={"AS_CI_RUN": "1"})),
    ("main-ahead-check/old-format-sync", _mac_old_format_sync),
    ("main-ahead-check/old-format-2", _mac_format_2),
    ("main-ahead-check/format-only", _mac_format_only),
    ("main-ahead-check/plugins-only", _mac_plugins_only),
    ("main-ahead-check/old-format-3", _mac_format_3),
    ("report-gate-check/remote-only-dev-test", _rg_remote_only),
    ("report-gate-check/missing-ran-category", _rg_missing_ran),
    ("report-gate-check/copy", _rg_copy),
    ("report-gate-check/no-results", _rg_no_results),
    ("report-gate-check/old-table", _rg_old_table),
    ("report-gate-check/header", _rg_header),
    ("report-gate-check/pipes", _rg_pipes),
    ("worktree-setup/alespec-docs", _wts_alespec_docs),
    ("pr-round/fresh-not-moved", _fr_not_moved),
    ("pr-round/fresh-sandbox-free", _fr_sandbox_free),
    ("pr-round/fresh-code-after", _fr_code_after),
    ("pr-round/fresh-main-ahead", _fr_main_ahead),
    ("pr-round/fresh-local-ahead", _fr_local_ahead),
    ("pr-round/fresh-fetch-failed", _fr_fetch_failed),
    ("pr-round/fresh-quick-flow", _fr_quick_flow),
    ("pr-round/skip-framework-files", _fr_skip_framework_files),
    ("pr-round/fresh-after-fix-loop", _fl_fresh),
    ("pr-round/skip-after-fix-loop", _fl_skip),
    ("pr-round/no-fingerprint-reason", _nf_reason),
    ("pr-round/fresh-untracked-ignored", _fr_untracked_ignored),
    ("pr-round/fresh-untracked-left", _fr_untracked_left),
    ("pr-round/skip-untracked-left", _fr_skip_untracked_left),
    ("pr-round/fresh-old-formula-no-tree", _fr_old_formula_no_tree),
    ("run-tests/untracked-warning", _rt_untracked_warning),
    ("validate-gate-check/untracked-not-revalidate", _vg_untracked_not_revalidate),
    ("run-tests/code-fingerprint", _rt_code_fingerprint),
    ("run-tests/junit-glob", _rt_junit_glob),
    ("framework-files/ignored-excluded-dir", _ff_ignored_excluded_dir),
    ("framework-files/gitignore-not-code", _ff_gitignore_not_code),
    ("framework-files/ignored-untracked-dropped", _ff_ignored_untracked_dropped),
    ("framework-files/racy-index", _ff_racy_index),
    ("run-tests/failed-round", _rt_failed_round),
    ("validate-gate-check/revalidate", _vg_revalidate),
    ("validate-gate-check/no-fingerprint", _vg_no_fingerprint),
    ("run-tests/dev-test-attempts", _dtr_attempts),
    ("run-tests/dev-deploy-pass", _dd_pass),
    ("run-tests/dev-deploy-skip-reasons", _dd_skip_reasons),
    ("run-tests/dev-deploy-fail-diag", _dd_fail_diag),
    ("run-tests/dev-deploy-env-error", _dd_env_error),
    ("run-tests/dev-deploy-rollback-on-stop", _dd_rollback_on_stop),
    ("run-tests/dev-deploy-pr-validate-skip", _dd_pr_validate_skip),
    ("validate-gate-check/diff-deploy-drift", _vg_diff_deploy_drift),
    ("run-tests/quick-flow-deploy-conditions", _rt_quick_flow_deploy_conditions),
    ("run-tests/deploy-trial-no-sandbox", _rt_trial_no_sandbox),
    ("run-tests/deploy-trial-no-dev-deploy", _rt_trial_no_dev_deploy),
    ("run-tests/deploy-trial-no-package-smoke", _rt_trial_no_package_smoke),
    ("run-tests/deploy-trial-ci-runs-sandbox", _rt_trial_ci_runs_sandbox),
    ("run-tests/deploy-affected-two-lines", _rt_deploy_affected_two_lines),
    ("run-tests/quick-flow-missing-field-yes", _rt_quick_flow_missing_field_yes),
    ("analyze-gate-check/da1-trial-missing", _ag_da1_trial_missing),
    ("analyze-gate-check/da1-trial-no-without-reason", _ag_da1_trial_no_without_reason),
    ("analyze-gate-check/da2-da4-off-on-no", _ag_da2_da4_off_on_no),
    ("validate-gate-check/start-trial-missing", _vg_start_trial_missing),
    ("validate-gate-check/start-trial-missing-pr-validate-ok", _vg_start_trial_missing_pr_validate_ok),
    ("validate-gate-check/expected-no-sandbox-on-no", _vg_expected_no_sandbox_on_no),
    ("pr-round/skip-deploy-trial-no-refused", _fr_skip_trial_no_refused),
    ("run-tests/deploy-not-managed", _rt_deploy_not_managed),
    ("docs-tree-check/index-order", _dg_index_order),
    ("docs-tree-check/point-reference", _dg_point_reference),
    ("version-bump/no-product-change", _vb_no_product_change),
    ("cycle-status/no-bump", _cs_no_bump),
    ("ci-run-review-merge/ce4b-none", _ci_ce4b_none),
    ("round-log/support-round-pass", _rl_support_round_pass),
    ("failure-counter/support-round-pass", _fc_support_round_pass),
    ("phase-close/support-round", _pcl_support_round),
    ("pr-round/fresh-support-round", _fr_fresh_support_round),
    ("pr-round/skip-support-round", _fr_skip_support_round),
    ("validate-gate-check/support-round-pass", _vg_support_round_pass),
    ("validate-gate-check/support-round-product-since", _vg_support_round_product_since),
    ("validate-gate-check/support-no-quick-category", _vg_support_no_quick_category),
    ("validate-gate-check/support-quick-dev-test-only", _vg_support_quick_dev_test_only),
    ("validate-gate-check/support-qf-no-categories", _vg_support_qf_no_categories),
    ("run-tests/product-change-none", _pc_none),
    ("run-tests/product-change-support-only", _pc_support_only),
    ("run-tests/product-change-mixed", _pc_mixed),
    ("run-tests/product-change-deploy-override", _pc_deploy_override),
    ("run-tests/product-change-base", _pc_base),
    ("run-tests/product-change-bump-only-excluded", _pc_bump_only_excluded),
    ("run-tests/product-change-bump-and-cycle-change", _pc_bump_and_cycle_change),
    ("run-tests/product-change-untracked", _pc_untracked),
    ("run-tests/product-change-readme", _pc_readme),
    ("run-tests/product-change-conventions-support-only", _pc_conventions_support_only),
    ("run-tests/product-change-conventions-other-section", _pc_conventions_other_section),
    ("run-tests/dev-deploy-dev-test-folder", _dd_dev_test_folder),
    ("analyze-gate-check/l37-deploy-tls", _l37_deploy_tls),
    ("analyze-gate-check/l37-marks", _l37_marks),
    ("analyze-gate-check/l37-training-profile", _l37_training_profile),
    ("analyze-gate-check/l37-training-cycle", _l37_training_cycle),
    ("run-tests/dev-deploy-attempt-block", _dd_attempt_block),
    ("run-tests/deploy-failure-no-rollback", _dd_deploy_failure_no_rollback),
    ("validate-gate-check/dev-deploy-expected", _vg_dev_deploy_expected),
    ("run-tests/dev-test-exit-codes", _dtr_exit_codes),
    ("run-tests/dev-test-skip-gate", _dtr_deploy_skip_gate),
    ("failed-validation/env-open", _fv_env_open),
    ("failed-validation/close-user-skip", _fv_close_user_skip),
    ("run-tests/dev-test-user-skip", _dtr_user_skip),
    ("phase-close/stop-kinds", _pcl_stop_kinds),
    ("phase-close/synchronize-validated", _pcl_sync_validated),
    ("analyze-gate-check/dev-test-local", _dt_plan_gate),
    ("run-tests/dev-test-local-lint", _dt_lint),
    ("run-tests/dev-test-local-phase", _dt_phase),
    ("framework-files/alespec-plugins", _pl_project_owned),
    ("install-helper/plugins-upgrade", _install_plugins_upgrade),
    ("install-helper/plugin-list-marked-forms", _install_plugin_marked_forms),
    ("install-helper/history-forms", _history_forms),
    ("install-helper/history-discover", _history_discover),
    ("install-helper/history-update", _history_update),
    ("install-helper/history-real-file", _history_real_file),
    ("conventions-check/upgrade-7", _cc_upgrade),
    ("conventions-check/upgrade-8-prefix", _cc_upgrade_prefix),
    ("main-ahead-check/suspended", _mac_suspended(True)),
    ("main-ahead-check/suspended-no-vcs", _mac_suspended(False)),
    ("main-ahead-check/undecided-required", _mac_undecided),
    ("main-ahead-check/write-spec-deploy-warning", _mac_deploy_warning),
    ("readers/phase-close-pr-submission", _phase_close_pr),
    ("phase-close/after-merge", _phase_close_after_merge),
    ("phase-close/09a-sdd-mode", _phase_close_09a_sdd),
    ("phase-close/bugfix-resume-09", _pcl_resume_09),
    ("phase-close/bugfix-resume-validated", _pcl_resume_validated),
    ("phase-close/bugfix-resume-09b", _pcl_resume_09b),
    ("phase-close/bugfix-resume-09a-centralized", _pcl_resume_09a_centralized),
    ("phase-close/bugfix-resume-09a-isolated", _pcl_resume_09a_isolated),
    ("phase-close/bugfix-resume-09c", _pcl_resume_09c),
    ("install/agent-gitignore", _agent_gitignore),
    ("plugins/sonar-podman-hidden", _sonar_podman_hidden),
    ("install/training-banner-on-write", _training_banner_on_write),
    ("finish-pr/github", _finish_pr_github),
    ("finish-pr/setup", _finish_pr_setup),
    ("finish-pr/reused-branch", _finish_pr_reused_branch),
    ("setup-branch/modes", _setup_branch),
    ("setup-branch/install-files", _setup_branch_install_files),
    ("phase-close/00-branch", _phase_close_00_branch),
    ("finish-pr/gitlab", _finish_pr_gitlab),
    ("finish-pr/stops", _finish_pr_stops),
    ("phase-close/bugfix-resume-09c-ci", _pcl_resume_09c_ci),
    ("phase-close/bugfix-resume-worktree", _pcl_resume_worktree),
    ("phase-close/bugfix-resume-switch", _pcl_resume_switch),
    ("phase-close/bugfix-resume-other-open", _pcl_resume_other_open),
    ("phase-close/bugfix-no-suspended", _pcl_no_suspended),
    ("phase-close/bugfix-resume-novcs", _pcl_resume_novcs),
    ("phase-close/08-novcs", _pcl_cycle_end_novcs("08")),
    ("phase-close/validate-quick-flow-novcs", _pcl_cycle_end_novcs("validate-quick-flow")),
    ("phase-close/cycle-end-invalid-value", _pcl_cycle_end_invalid),
    ("phase-close/report-bug-not-a-bug", _phase_close_not_a_bug),
    ("readers/deploy-state-https", _deploy_state_https),
    ("readers/deploy-state-trial-contradiction", _deploy_state_contradiction),
    ("readers/deploy-state-no-files-row", _deploy_state_no_files_row),
    ("readers/sandbox-needed", _sandbox_open("needed")),
    ("readers/sandbox-planned", _sandbox_open("planned")),
    ("readers/ci-skip-undecided", _ci_skip_undecided),
    ("ci-run-review-merge/ce-pre-plugins", _ci_pre_plugins),
    ("ci-run-review-merge/after-merge", _ci_after_merge),
    ("ci-run-review-merge/preflight-points", _ci_pre_points),
    ("ci-run-review-merge/before-merge", _ci_before_merge),
    ("ci-run-review-merge/ce-pre-format", _ci_pre_format),
    ("git-preflight/branches", _gp_branches),
    ("git-preflight/no-vcs", _gp_no_vcs),
    ("cycle-open/next-remote", _co_next_remote),
    ("cycle-open/create-forms", _co_create_forms),
    ("cycle-open/jira", _co_jira),
    ("cycle-open/not-template", _co_not_template),
    ("cycle-open/no-vcs", _co_no_vcs),
    ("cycle-open/list-open", _co_list_open),
    ("cycle-open/list-open-was-suspended", _co_list_open_was_suspended),
    ("cycle-ids/priority-tag", _cids_priority_tag),
    ("cycle-renumber/insert-before-running", _crn_insert_before_running),
    ("cycle-renumber/insert-twice", _crn_insert_twice),
    ("cycle-renumber/stops", _crn_stops),
    ("cycle-renumber/running-cycle", _crn_running_cycle),
    ("roadmap-merge/renumbered", _rmerge_renumbered),
    ("write-scope-check/renumbered-base", _wsc_renumbered_base),
    ("pr-round/renumbered-doc-sync", _pr_renumbered_doc_sync),
    ("contract-guard/renumbered", _cg_renumbered),
    ("main-ahead-check/suspension-priority", _mac_suspension_priority),
    ("phase-close/priority-resume", _pcl_priority_resume),
    ("cycle-open/priority-create", _co_priority_create),
    ("cycle-open/list-open-renamed-remote", _co_list_open_renamed_remote),
    ("phase-commit/table", _pcm_table),
    ("phase-commit/close-gate", _pcm_close_gate),
    ("phase-commit/close-fingerprint-untracked", _cf_untracked),
    ("phase-commit/close-fingerprint-changed", _cf_changed),
    ("phase-commit/close-fingerprint-add", _cf_add),
    ("phase-commit/close-fingerprint-pr-validate", _cf_pr_validate),
    ("phase-commit/close-fingerprint-prestaged", _cf_prestaged),
    ("phase-commit/foreign-specs-untracked", _fs_untracked),
    ("phase-commit/foreign-specs-planning-once", _fs_planning_once),
    ("phase-commit/foreign-specs-own-stage", _fs_own_stage),
    ("phase-commit/implement-code-left", _pcm_implement_code_left),
    ("phase-commit/spec-gate-stamp", _pcm_spec_gate_stamp),
    ("phase-commit/doc-sync-temp", _pcm_doc_sync_temp),
    ("phase-commit/doc-sync-open", _pcm_doc_sync_open),
    ("phase-commit/src1-open", _pcm_src1_open),
    ("phase-commit/src1-roadmap", _pcm_src1_roadmap),
    ("phase-commit/outside-keep", _pcm_outside),
    ("phase-commit/no-vcs", _pcm_no_vcs),
    ("phase-commit/missing-script", _pcm_missing_script),
    ("phase-commit/quick-flow-message", _pcm_quick_flow),
    ("phase-commit/report-bug-secret", _pcm_bugfix_secret),
    ("phase-commit/generated-files", _pcm_generated_files),
    ("secrets-check/paths", _sx_paths),
    ("secrets-check/exception-list", _sx_exceptions),
    ("secrets-check/staged", _sx_staged),
    ("phase-commit/secret-exception", _pcm_secret_exception),
    ("phase-commit/request-file", _pcm_request_file),
    ("alespec-issue/scan-strict", _ai_scan_strict),
    ("alespec-issue/send-gate", _ai_send_gate),
    ("alespec-issue/github-labels", _ai_github_labels),
    ("alespec-issue/no-jira-target", _ai_no_jira),
    ("product-text-check/customer-names", _pt11),
    ("phase-close/copilot-effort", _phase_close_effort),
    ("improvement-gate/issues", _gate_issues),
    ("improvement-gate/next-number-branches", _gate_next_number_branches),
    ("improvement-gate/bilingual", _gate_bilingual),
    ("improvement-gate/can-merge-plan-type", _gate_can_merge_plan_type),
    ("improvement-gate/doc-check", _gate_doc_check),
    ("improvement-gate/release-issues", _gate_release_issues),
    ("product-text-check/description-length", _pt12),
    ("analyze-gate-check/terse-output", _ag_terse),
    ("install/on-demand-deps", _on_demand_deps),
    ("test-substance-check/playwright", _tsc_playwright),
    ("test-substance-check/unittest-pattern", _tsc_unittest_pattern),
    ("test-inventory-check/unittest-paths", _tic_unittest_paths),
    ("test-inventory-check/layout", _tic_layout),
    ("check-log-append/quoted-args", _cla_quoted_args),
    ("ds22-gate-check/cycle-dir", _ds22_cycle_dir),
    ("failure-counter/under-test-report", _fc_misplaced),
    ("main-ahead-check/missing-section", _missing_section),
    ("main-ahead-check/quick-flow-return", _qf_return_gate),
    ("main-ahead-check/quick-flow-return-no-vcs", _qf_return_no_vcs),
    ("phase-commit/quick-flow-pe1", _qf_pe1),
    ("round-log/items-file", _round_log_files),
    ("cycle-status/bug-results", _cs_bug_results),
    ("dod-check/evidence-label", _dod_evidence_label),
    ("dod-check/text-cases", _dod_text_cases),
    ("dod-check/plan-chain", _dod_plan_chain),
    ("dod-check/ti-reuse", _dod_ti_reuse),
    ("dod-check/cmd-plan-chain", _dod_cmd_plan_chain),
    ("manual-test-gate-check/mg12-ti-refs", _mtg_mg12_ti_refs),
    ("analyze-gate-check/open-assumption", _ag_open_assumption),
    ("small-change-check/levels", _scc_levels),
    ("cycle-open/small-change", _sc_open),
    ("phase-commit/small-change-merge", _sc_commit("no")),
    ("phase-commit/small-change-pr", _sc_commit("yes")),
    ("phase-commit/small-change-not-ff", _sc_not_ff),
    ("version-bump/small-change", _sc_version),
    ("main-ahead-check/small-change", _sc_entry),
    ("install/python-prefix", _python_prefix),
    ("encoding/cp1252", _cp1252),
    ("list-format-check/series", _lf_series),
    ("list-format-check/errors", _lf_errors),
    ("phase-commit/list-format", _pcm_list_format),
    ("analyze-gate-check/send-back", _ag_send_back),
    ("analyze-gate-check/https-test-list", _ag_https_test_list),
    ("analyze-gate-check/ev5-local-tag", _ag_ev5_local_tag),
    ("analyze-gate-check/ti1-reference", _ag_ti1_reference),
    ("analyze-gate-check/tr-reuse", _ag_tr_reuse),
    ("analyze-gate-check/p4-deleted-task", _ag_p4_deleted_task),
    ("analyze-gate-check/analyzed-state-sha", _ag_analyzed_state_sha),
    ("analyze-gate-check/s3-code-only", _ag_s3_code_only),
    ("analyze-gate-check/deploy-conditions-files", _ag_deploy_conditions_files),
    ("analyze-gate-check/deploy-conditions-config-env", _ag_deploy_conditions_config_env),
    ("analyze-gate-check/deploy-conditions-config-deploy-source", _ag_deploy_conditions_config_deploy_source),
    ("analyze-gate-check/da4-missing-field", _ag_da4_missing_field),
    ("analyze-gate-check/da4-no-dev-test-row", _ag_da4_no_dev_test_row),
    ("analyze-gate-check/da4-dev-config-coverage", _ag_da4_dev_config_coverage),
    ("analyze-gate-check/da4-route-no-pr", _ag_da4_route_no_pr),
    ("analyze-gate-check/da4-deploy-not-ready", _ag_da4_deploy_not_ready),
    ("analyze-gate-check/r1-outside-repo", _ag_r1_outside_repo),
    ("manual-test-gate-check/mg8-outside-repo", _mtg_mg8_outside_repo),
    ("manual-test-gate-check/mg11-ts-refs", _mtg_mg11_ts_refs),
    ("cycle-status/send-back", _cs_send_back),
    ("conventions-check/values", _cc_values),
    ("conventions-check/json", _cc_json),
    ("conventions-check/get", _cc_get),
    ("conventions-check/deploy-conditions", _cc_deploy_conditions),
    ("conventions-check/support-code", _cc_support_code),
    ("main-ahead-check/format-4", _mac_format_4),
    ("main-ahead-check/bad-value", _mac_bad_value),
    ("ci-run-review-merge/ce-pre-values", _ci_pre_values),
    ("ci-run-review-merge/no-merge", _ci_no_merge),
    ("round-log/open-wrong-form", _rl_open_wrong_form),
    ("run-tests/phase-folder-name", _rt_phase_folder),
    ("install/ci-agent-effort", _install_ci_agent_effort),
    ("install/ci-agent-none", _install_ci_agent_none),
    ("alespec-version/format-line-lang", _av_format_line_lang),
    ("cycle-open/planned-behind", _co_planned_behind),
    ("cycle-open/planned-refs", _co_planned_refs),
    ("cycle-open/check-renumber", _co_check_renumber),
    ("cycle-open/drop-planned", _co_drop_planned),
    ("cycle-ids/parse-sort", _cid_parse_sort),
    ("cycle-ids/split", _cid_split),
    ("cycle-open/bugfix-no-running", _co_bugfix_no_running),
    ("cycle-open/bugfix-before-running", _co_bugfix_before_running),
    ("cycle-open/bugfix-before-merged-sub", _co_bugfix_before_merged_sub),
    ("cycle-open/bugfix-before-first", _co_bugfix_before_first),
    ("cycle-open/bugfix-padding", _co_bugfix_padding),
    ("cycle-open/bugfix-before-bugfix", _co_bugfix_before_bugfix),
    ("cycle-open/list-open-subcycle", _co_list_open_subcycle),
    ("cycle-open/bugfix-quick-flow-name", _co_bugfix_quick_flow_name),
    ("cycle-open/check-roadmap-subcycle", _co_check_roadmap_subcycle),
    ("cycle-open/abandon-subcycle", _co_abandon_subcycle),
    ("cycle-open/branch-ref-format", _co_branch_ref_format),
    ("cycle-open/qf-running-cycle", _co_qf_running_cycle),
    ("cycle-open/orphan-cycle-folder", _co_orphan_cycle_folder),
    ("main-ahead-check/suspension-subcycle", _mac_suspension_subcycle),
    ("main-ahead-check/suspension-later-bugfix", _mac_suspension_later_bugfix),
    ("roadmap-merge/subcycle-order", _rmerge_subcycle_order),
    ("ci-run-skill/resolve-subcycle", _cis_resolve_subcycle),
    ("version-bump/bugfix-tag", _vb_bugfix_tag),
    ("cycle-status/subcycle-order-and-flow", _cs_subcycle_order_and_flow),
    ("roadmap-close/subcycle-heading", _rcl_subcycle_heading),
    ("run-tests/subcycle-folder", _sub_folder("run-tests")),
    ("analyze-gate-check/subcycle-folder", _sub_folder("analyze-gate-check")),
    ("tc8-gate-check/subcycle-folder", _sub_folder("tc8-gate-check")),
    ("test-inventory-check/subcycle-folder", _sub_folder("test-inventory-check")),
    ("pr-round/subcycle-folder", _sub_folder("pr-round")),
    ("ds22-gate-check/subcycle-folder", _sub_folder("ds22-gate-check")),
    ("cycle-status/subcycle-folder", _sub_folder("cycle-status")),
    ("main-ahead-check/subcycle-folder", _sub_folder("main-ahead-check")),
    ("cycle-open/subcycle-folder", _sub_folder("cycle-open")),
    ("write-scope-check/subcycle-folder", _sub_folder("write-scope-check")),
    ("roadmap-close/subcycle-folder", _sub_folder("roadmap-close")),
    ("phase-close/subcycle-folder", _sub_folder("phase-close")),
    ("git-preflight/subcycle-folder", _sub_folder("git-preflight")),
    ("phase-commit/subcycle-folder", _sub_folder("phase-commit")),
    ("cycle-open/roadmap-errors", _co_roadmap_errors),
    ("cycle-open/history-and-running", _co_history_and_running),
    ("cycle-open/abandon-planned", _co_abandon_planned),
    ("cycle-open/abandon-edges", _co_abandon_edges),
    ("phase-commit/abandon", _pcm_abandon),
    ("phase-commit/ci-skip-ci", _pcm_ci_skip_ci),
    ("ci-run-review-merge/push-skip-guard", _ci_push_skip_guard),
    ("ci-run-skill/resolve-cycle-merged", _cis_resolve_merged),
    ("ci-run-skill/no-merge-skill", _cis_no_merge_skill),
    ("main-ahead-check/pending-proposal", _mac_pending_proposal),
    ("review-diff/framework-files", _rdf_framework_files),
    ("framework-files/platform-dirs", _ff_platform_dirs),
    ("glab-stub/subcommands", _glab_stub),
    ("ci-status/gitlab-post", _cst_gitlab_post),
    ("ci-status/gitlab-token", _cst_gitlab_token),
    ("ci-run-review-merge/gitlab-no-merge", _ci_gitlab_no_merge),
    ("ci-run-review-merge/gitlab-mr-comment", _ci_gitlab_mr_comment),
    ("ci-run-review-merge/gitlab-ci-inputs", _ci_gitlab_ci_inputs),
    ("ci-run-review-merge/gitlab-local-base", _ci_gitlab_local_base),
    ("ci-run-review-merge/local-provider", _ci_local_provider),
    ("ci-run-review-merge/github-compare", _ci_github_compare),
    ("ci-run-skill/pr-exists-provider", _cis_pr_exists_provider),
]


# A `T0/completeness` ezek esetét kéri számon (a script neve = az eset első tagja).
# A validált és a commitolt kód láncának garanciái (forgatókönyvek és véletlen sorozatok): `t0chain.py`.
from . import t0chain  # noqa: E402

CASES += [
    ("external-review-check/flow-github", _er_flow("GitHub", "squash")),
    ("external-review-check/flow-gitlab", _er_flow("GitLab", "merge")),
    ("external-review-check/self-merge-github", _er_self_merge("GitHub")),
    ("external-review-check/self-merge-gitlab", _er_self_merge("GitLab")),
    ("external-review-check/rejected-github", _er_rejected("GitHub")),
    ("external-review-check/rejected-gitlab", _er_rejected("GitLab")),
    ("external-review-check/can-create", _er_can_create),
    ("external-review-check/no-provider", _er_no_provider),
    ("external-review-check/phase-03a-gitlab", _er_phase_03a),
    ("phase-commit/external-review-github", _pcm_external_review("GitHub")),
    ("phase-commit/external-review-gitlab", _pcm_external_review("GitLab")),
    ("main-ahead-check/external-review", _mac_external_review),
    ("main-ahead-check/external-review-rejected", _mac_external_review_rejected),
    ("cycle-open/review-branch", _co_review_branch),
    ("main-ahead-check/review-skill-fields", _mac_review_skill_fields),
    ("ci-run-review-merge/review-pr-skip", _ci_review_pr_skip),
    ("ci-run-review-merge/setup-pr-skip", _ci_setup_pr_skip),
    ("ci-run-review-merge/review-pr-wrong-base", _ci_review_pr_wrong_base),
    ("ci-run-review-merge/cycle-pr-bad-target-field", _ci_cycle_pr_bad_target),
    ("gh-stub/review", _gh_stub_review),
    ("glab-stub/review", _glab_stub_review),
]

CASES += t0chain.CASES
# A plugin-modell: a pont-futtató és a betöltő.
from . import t0targeted  # noqa: E402

CASES += t0targeted.CASES
from . import t0plugins  # noqa: E402

CASES += t0plugins.CASES
from . import t0plugins_sonar  # noqa: E402

CASES += t0plugins_sonar.CASES
from . import t0plugins_factory  # noqa: E402

CASES += t0plugins_factory.CASES
from . import t0plugins_notify  # noqa: E402

CASES += t0plugins_notify.CASES
from . import t0plugins_jira  # noqa: E402

CASES += t0plugins_jira.CASES
from . import t0plugins_confluence  # noqa: E402

CASES += t0plugins_confluence.CASES
from . import t0plugins_gitleaks  # noqa: E402

CASES += t0plugins_gitleaks.CASES
from . import t0plugins_trivy_fs  # noqa: E402

CASES += t0plugins_trivy_fs.CASES
from . import t0plugins_zap  # noqa: E402

CASES += t0plugins_zap.CASES
from . import t0plugins_testmo  # noqa: E402

CASES += t0plugins_testmo.CASES
from . import t0cli  # noqa: E402

CASES += t0cli.CASES
from . import t0workdir  # noqa: E402

CASES += t0workdir.CASES

# ── training_banner — a gyakorló mód figyelmeztetése ─────────────────────────────

def _tb_tools(ctx, training=True):
    """A scriptek másolata egy platform-mappában, a nyilvántartással (`training_mode`), a
    validálás záró kapuja zöld csonkkal — mint a telepített fa."""
    base = ctx.workdir / ("keret-gyakorlo" if training else "keret-normal")
    tools = base / "scripts"
    if not tools.is_dir():
        shutil.copytree(SCRIPTS, tools, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(SCRIPTS.parent / "lang", base / "lang")
        (tools / "validate-gate-check.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
        (tools / "phase-close-links.json").write_text("{}\n", encoding="utf-8")
        info = {"schema": 2, "platform": "claude", "files": {}}
        if training:
            info["training_mode"] = True
        (base / "alespec-install.json").write_text(json.dumps(info) + "\n", encoding="utf-8")
    return tools


def _ta_tools(ctx, training):
    """A scriptek másolata egy platform-mappában, a nyilvántartással — a valódi záró kapuval."""
    base = ctx.workdir / ("ta-gyakorlo" if training else "ta-normal")
    tools = base / "scripts"
    if not tools.is_dir():
        shutil.copytree(SCRIPTS, tools, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(SCRIPTS.parent / "lang", base / "lang")
        info = {"schema": 2, "platform": "claude", "files": {}}
        if training:
            info["training_mode"] = True
        (base / "alespec-install.json").write_text(json.dumps(info) + "\n", encoding="utf-8")
    return tools


def _ta_accept(ctx):
    """Gyakorló elfogadás (`training-accept.py`): bukott kör után a záró kapu (`validate-gate-check.py
    --stage close --require-review`) `exit 1`; éles telepítésben a rekord nem írható (`exit 2`);
    gyakorló telepítésben a rekord után a kapu `exit 0`, a ✗ sorok `⚠ … gyakorló elfogadás`-ként;
    ugyanaz a rekord éles scriptekkel nem számít; egy újabb lezárt kör után a rekord érvényét veszti."""
    problems = []
    cyc = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x")
    gy, normal = _ta_tools(ctx, True), _ta_tools(ctx, False)
    env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        env.pop(k, None)
    run = lambda tools, name, *a: ctx.run([sys.executable, str(tools / name), *a], cwd=root, env=env,  # noqa: E731
                                          stdin_devnull=True, timeout=120)
    report = f"{cyc}/test-report/validate/validation-report.md"

    def round_(n, result):
        r = run(gy, "round-log.py", "open", report, "--type", "full", "--timestamp", f"2026-12-01 10:0{n}")
        expect(r, 0, problems=problems, label=f"a {n}. kör nyitása")
        rd = root / cyc / "test-report" / "validate" / f"round-0{n}"
        rd.mkdir(parents=True, exist_ok=True)
        (rd / "close.json").write_text(json.dumps({"steps": [], "findings": [
            {"id": "MF-01", "severity": "Must fix", "what": "a hiba — src/a.py:1", "state": "new"}],
            "decision": "FAIL"}), encoding="utf-8")
        r = run(gy, "round-log.py", "close", report, "--result", result, "--timestamp", f"2026-12-01 10:1{n}",
                "--findings-file", str(rd / "close.json"))
        expect(r, 0, problems=problems, label=f"a {n}. kör zárása")

    gate = lambda tools: run(tools, "validate-gate-check.py", cyc, "--folder", "validate", "--stage", "close",  # noqa: E731
                             "--conventions", "conventions.md", "--require-review")
    round_(1, "FAIL")
    expect(gate(gy), 1, "MF-01", problems=problems, label="a kapu a rekord előtt")
    acc = ("--item", "MF-01", "--reason", "körkorlát", "--timestamp", "2026-12-01 10:20")
    expect(run(normal, "training-accept.py", cyc, *acc), 2, "--training-mode", problems=problems,
           label="éles telepítésben")
    expect(run(gy, "training-accept.py", cyc, *acc), 0, "training-accept.json", problems=problems,
           label="gyakorló telepítésben")
    r = gate(gy)
    expect(r, 0, "MF-01", problems=problems, label="a kapu a rekorddal")
    if "\n  ✗ " in r.stdout or "\n  ⚠ " not in r.stdout:
        problems.append(f"a rekorddal is ✗ sor maradt, vagy nincs ⚠: {r.stdout[-400:]}")
    expect(gate(normal), 1, problems=problems, label="éles scriptekkel a rekord nem számít")
    round_(2, "FAIL")
    expect(gate(gy), 1, "MF-01", problems=problems, label="egy újabb kör után a rekord elavult")
    return done(ctx, problems)

# ── T7 — the missing parallel mark (a suggestion) ────────────────────────────

T7_PROBE = r"""
import importlib.util, json, sys
sys.path.insert(0, sys.argv[1])
spec = importlib.util.spec_from_file_location("agc", sys.argv[1] + "/analyze-gate-check.py")
agc = importlib.util.module_from_spec(spec); spec.loader.exec_module(agc)
from lang_keys import fld
class F:
    def __init__(self): self.sug, self.must = [], []
    def add(self, rule, phase, msg): self.must.append(rule)
    def suggest(self, rule, phase, msg): self.sug.append(rule)
out = {}
for name, text in json.loads(sys.stdin.read()).items():
    f = F(); agc.check_parallel_missing(text.replace("{NOPAR}", fld("f_no_parallel")), f)
    out[name] = {"sug": f.sug, "must": f.must}
print(json.dumps(out))
"""


def _ag_t7_parallel_missing(ctx):
    """`T7`: a group with three `[RED]` tasks into three separate files without `⟂` → one `Suggested`
    (never a `Must fix`); the same with the exception line (`<field:f_no_parallel>: …`), or marked, or
    with two tasks only, or a shared file, or three `[GREEN]` tasks → no signal."""
    def group(tasks, extra=""):
        return "## Group 1 — plan [P-A]\n" + extra + "\n" + "\n".join(tasks) + \
            "\n- [ ] T099 [CHECK] Run: `npm test` — plan [P-A]\n"
    red = [f"- [ ] T00{i} [RED] write test {i} — `test/t{i}.test.ts` — plan [P-A] — test [TC-0{i}]" for i in (1, 2, 3)]
    marked = [r.replace(" — plan", " — plan").rstrip() + f" ⟂ {', '.join(f'T00{j}' for j in (1, 2, 3) if j != i)}"
              for i, r in zip((1, 2, 3), red)]
    shared = red[:2] + ["- [ ] T003 [RED] write test 3 — `test/t1.test.ts` — plan [P-A] — test [TC-03]"]
    green = [r.replace("[RED]", "[GREEN]").replace("test/t", "src/m") for r in red]
    texts = {"red3": group(red), "exempt": group(red, "**{NOPAR}:** T002 builds on T001's fixture"),
             "marked": group(marked), "two": group(red[:2]), "shared": group(shared), "green3": group(green)}
    r = ctx.run([sys.executable, "-c", T7_PROBE, str(SCRIPTS)], input=json.dumps(texts), timeout=60)
    try:
        got = json.loads(r.stdout)
    except ValueError:
        return Result("fail", f"probe: rc={r.returncode} {r.stderr[-300:]}")
    problems = []
    want = {"red3": ["T7"], "exempt": [], "marked": [], "two": [], "shared": [], "green3": []}
    for name, sug in want.items():
        if got[name]["sug"] != sug or "T7" in got[name]["must"]:
            problems.append(f"{name}: suggested={got[name]['sug']} must={got[name]['must']} (expected {sug}, no Must fix)")
    return done(ctx, problems)


# ── the common reader of the training acceptance ─────────────────────────────

# The scripts that decide from the verdict of `validate/`, `dev-test/` or `pr-validate/`: they read
# the round report (`rr.closed_rounds`, `rr.report_path(`) or keep their own `last_closed_round`.
# Each must ask `training_banner.training_accepted`; nobody may load `training-accept.py` itself.
VERDICT_READER_RE = re.compile(r"\brr\.(?:closed_rounds|report_path)\(|^def last_closed_round\b", re.MULTILINE)
OWN_LOADER_RE = re.compile(r"training-accept\.py[\"']\s*\)|spec_from_file_location\([^)]*training.accept")
# named exceptions, with the reason
READER_EXCEPTIONS = {
    "round_report.py": "the definition of the report reader itself",
    "training-accept.py": "the writer of the record (its `active()` delegates to the common reader)",
    "contract-guard.py": "the contract guard compares review IDs of the rounds, it does not judge a verdict",
    "training_banner.py": "the common reader itself",
}


def reader_inventory_problems(scripts_dir):
    """The verdict readers that bypass the common reader, and the own loaders of the record."""
    problems = []
    for path in sorted(Path(scripts_dir).glob("*.py")):
        text = path.read_text(encoding="utf-8")
        if OWN_LOADER_RE.search(text) and path.name != "training-round.py":
            problems.append(f"{path.name}: loads training-accept.py itself — use training_banner.training_accepted")
        if path.name in READER_EXCEPTIONS:
            continue
        if VERDICT_READER_RE.search(text) and "training_banner.training_accepted" not in text:
            problems.append(f"{path.name}: decides from a round verdict without training_banner.training_accepted")
    return problems


def _ta_reader_inventory(ctx):
    """The reader inventory: every script that decides from a round verdict calls
    `training_banner.training_accepted`, and no script loads `training-accept.py` itself — green
    on the product; red on a copy where one reader gets its own loader back."""
    problems = [f"product: {p}" for p in reader_inventory_problems(SCRIPTS)]
    copy = ctx.workdir / "scripts"
    shutil.copytree(SCRIPTS, copy, ignore=shutil.ignore_patterns("__pycache__"))
    target = copy / "phase-close.py"
    text = target.read_text(encoding="utf-8").replace("training_banner.training_accepted", "_own_accept")
    text += ("\n\ndef _own_accept(cycle, folder):\n    import importlib.util\n"
             "    spec = importlib.util.spec_from_file_location(\"ta\", HERE / \"training-accept.py\")\n"
             "    return spec\n")
    target.write_text(text, encoding="utf-8")
    bad = reader_inventory_problems(copy)
    if not any("phase-close.py" in b for b in bad):
        problems.append(f"an own loader put back into phase-close.py was not caught: {bad}")
    return done(ctx, problems)


def _ta_readers_accept(ctx):
    """After the training acceptance at the round limit (the last closed round FAIL), the readers
    that judge the verdict see the cycle as validated: `phase-close.py validated()` (the
    synchronize-cycle branch) and `pr-round.py _green_round()`; with the normal scripts the same
    tree is not validated."""
    problems = []
    cyc = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x")
    gy, normal = _ta_tools(ctx, True), _ta_tools(ctx, False)
    env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        env.pop(k, None)
    run = lambda tools, name, *a: ctx.run([sys.executable, str(tools / name), *a], cwd=root, env=env,  # noqa: E731
                                          stdin_devnull=True, timeout=120)
    report = f"{cyc}/test-report/validate/validation-report.md"
    expect(run(gy, "round-log.py", "open", report, "--type", "full", "--timestamp", "2026-12-01 10:01"), 0,
           problems=problems, label="open the round")
    rd = root / cyc / "test-report" / "validate" / "round-01"
    rd.mkdir(parents=True, exist_ok=True)
    (rd / "close.json").write_text(json.dumps({"steps": [], "findings": [
        {"id": "MF-01", "severity": "Must fix", "what": "x — src/a.py:1", "state": "new"}],
        "decision": "FAIL"}), encoding="utf-8")
    (rd / "results.json").write_text(json.dumps({"commit": "abc1234"}), encoding="utf-8")
    expect(run(gy, "round-log.py", "close", report, "--result", "FAIL", "--timestamp", "2026-12-01 10:11",
               "--findings-file", str(rd / "close.json")), 0, problems=problems, label="close the round")

    probe = ("import importlib.util, sys; from pathlib import Path\n"
             "tools = Path(sys.argv[1]); sys.path.insert(0, str(tools))\n"
             "def load(n):\n"
             "    spec = importlib.util.spec_from_file_location(n.replace('-', '_'), tools / n)\n"
             "    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m\n"
             "pc = load('phase-close.py'); pr = load('pr-round.py')\n"
             "c = Path(sys.argv[2]); last, data, commit, why = pr._green_round(c)\n"
             "print('validated=%s green_commit=%s' % (pc.validated(c), commit))\n")

    def readers(tools):
        r = ctx.run([sys.executable, "-c", probe, str(tools), cyc], cwd=root, env=env, stdin_devnull=True,
                    timeout=120)
        return r.stdout.strip() + r.stderr.strip()[-300:]
    before = readers(gy)
    if "validated=False green_commit=None" not in before:
        problems.append(f"before the acceptance (training): {before}")
    expect(run(gy, "training-accept.py", cyc, "--item", "MF-01", "--reason", "round limit", "--timestamp",
               "2026-12-01 10:20"), 0, problems=problems, label="the acceptance")
    after = readers(gy)
    if "validated=True green_commit=abc1234" not in after:
        problems.append(f"after the acceptance (training): {after}")
    plain = readers(normal)
    if "validated=False green_commit=None" not in plain:
        problems.append(f"after the acceptance (normal scripts): {plain}")
    return done(ctx, problems)


def _ta_stopped(ctx):
    """E8 — `training-accept.py --stopped`: a validation stopped (`FAIL (megállt)`) with a failure description;
    in a production installation the record → `exit 2`; without `--failure` → `exit 2`; in a training
    installation the record (`stopped: true`), and after it the closing gate (`validate-gate-check.py --stage
    close`) → `exit 0` with ⚠ lines, `phase-close.py validated()` and `pr-round.py _green_round()` let it
    through, and `cycle-status.py` says "closed with a training acceptance (the validation stopped)"; the same
    tree with the production scripts stops. A stop before the first round: the record has no round, and
    `validated()` lets it through in training mode only."""
    problems = []
    cyc = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x")
    gy, normal = _ta_tools(ctx, True), _ta_tools(ctx, False)
    env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        env.pop(k, None)
    run = lambda tools, name, *a: ctx.run([sys.executable, str(tools / name), *a], cwd=root, env=env,  # noqa: E731
                                          stdin_devnull=True, timeout=120)
    report = f"{cyc}/test-report/validate/validation-report.md"
    probe = ("import importlib.util, sys; from pathlib import Path\n"
             "tools = Path(sys.argv[1]); sys.path.insert(0, str(tools))\n"
             "def load(n):\n"
             "    spec = importlib.util.spec_from_file_location(n.replace('-', '_'), tools / n)\n"
             "    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m\n"
             "pc = load('phase-close.py'); pr = load('pr-round.py')\n"
             "c = Path(sys.argv[2]); last, data, commit, why = pr._green_round(c)\n"
             "print('validated=%s green_commit=%s' % (pc.validated(c), commit))\n")

    def readers(tools, cycle=cyc):
        r = ctx.run([sys.executable, "-c", probe, str(tools), cycle], cwd=root, env=env, stdin_devnull=True,
                    timeout=120)
        return r.stdout.strip() + r.stderr.strip()[-300:]

    # a stop before the first round: no closed round, only the failure description
    early = "specs/cycle-02-y"
    (root / early / "test-report" / "validate").mkdir(parents=True)
    (root / early / "test-report" / "validate" / "failed-validation-01.md").write_text("# x\n", encoding="utf-8")
    stop0 = ("--stopped", "--failure", f"{early}/test-report/validate/failed-validation-01.md",
             "--reason", "env error", "--timestamp", "2026-12-09 10:00")
    expect(run(gy, "training-accept.py", early, *stop0), 0, "training-accept.json", problems=problems,
           label="a stop before the first round")
    if "validated=True" not in readers(gy, early) or "validated=False" not in readers(normal, early):
        problems.append(f"before the first round: {readers(gy, early)} / {readers(normal, early)}")

    expect(run(gy, "round-log.py", "open", report, "--type", "full", "--timestamp", "2026-12-09 10:01"), 0,
           problems=problems, label="open the round")
    rd = root / cyc / "test-report" / "validate" / "round-01"
    rd.mkdir(parents=True, exist_ok=True)
    (rd / "close.json").write_text(json.dumps({"steps": [], "findings": [
        {"id": "MF-01", "severity": "Must fix", "what": "x — src/a.py:1", "state": "new"}],
        "decision": "FAIL"}), encoding="utf-8")
    (rd / "results.json").write_text(json.dumps({"commit": "abc1234"}), encoding="utf-8")
    expect(run(gy, "round-log.py", "close", report, "--result", "FAIL", "--final", "FAIL (megállt)",
               "--timestamp", "2026-12-09 10:11", "--findings-file", str(rd / "close.json")), 0,
           problems=problems, label="close the round, stopped")
    failure = root / cyc / "test-report" / "validate" / "failed-validation-01.md"
    failure.write_text("# Failed validation 01\n", encoding="utf-8")
    stop = ("--stopped", "--failure", str(failure), "--item", "MF-01", "--reason", "the environment is missing",
            "--timestamp", "2026-12-09 10:20")
    gate = lambda tools: run(tools, "validate-gate-check.py", cyc, "--folder", "validate", "--stage", "close",  # noqa: E731
                             "--conventions", "conventions.md")
    expect(gate(gy), 1, "MF-01", problems=problems, label="the gate before the record")
    expect(run(normal, "training-accept.py", cyc, *stop), 2, "--training-mode", problems=problems,
           label="production installation")
    expect(run(gy, "training-accept.py", cyc, "--stopped", "--reason", "x", "--timestamp", "2026-12-09 10:20"), 2,
           "--failure", problems=problems, label="--stopped without --failure")
    expect(run(gy, "training-accept.py", cyc, *stop), 0, "failed-validation-01.md", problems=problems,
           label="the stopped record")
    rec = json.loads((root / cyc / "test-report" / "validate" / "training-accept.json").read_text(encoding="utf-8"))
    if rec.get("stopped") is not True or rec.get("failure") != "failed-validation-01.md" or rec.get("round") != 1:
        problems.append(f"the record: {rec}")
    r = gate(gy)
    expect(r, 0, "MF-01", "a validálás megállt", problems=problems, label="the gate with the record")
    if "\n  ✗ " in r.stdout:
        problems.append(f"a ✗ line is left with the record: {r.stdout[-400:]}")
    expect(gate(normal), 1, problems=problems, label="the gate with the production scripts")
    if "validated=True green_commit=abc1234" not in readers(gy):
        problems.append(f"the readers (training): {readers(gy)}")
    if "validated=False green_commit=None" not in readers(normal):
        problems.append(f"the readers (production): {readers(normal)}")
    r = run(gy, "cycle-status.py", cyc)
    expect(r, 0, "lezárva gyakorló elfogadással (a validálás megállt)", "failed-validation-01.md",
           problems=problems, label="cycle-status")
    r = run(normal, "cycle-status.py", cyc)
    if "lezárva gyakorló elfogadással" in r.stdout:
        problems.append("cycle-status with the production scripts shows the acceptance")
    return done(ctx, problems)

AN_TRAINING_PROBE = r"""
import importlib.util, sys, io, contextlib; from pathlib import Path
tools = Path(sys.argv[1]); sys.path.insert(0, str(tools))
def load(n):
    spec = importlib.util.spec_from_file_location(n.replace('-', '_'), tools / n)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
ag = load('analyze-gate-check.py'); cs = load('cycle-status.py')
c = Path(sys.argv[2]); fld, sec, st = ag.fld, ag.sec, ag.st
cols = [fld(k) for k in ("f_an_id", "f_category", "f_severity", "f_an_short", "f_target_phase", "f_user_requested")]
report = "\n".join([
    "# Cycle 01: x — Analyze report", "",
    "**%s:** %s" % (fld("f_status"), st("pass_training")),
    "**%s:** 2026-12-09 10:00" % fld("f_run_at"), "**%s:** x" % fld("f_current_step"),
    "**%s:** 1 / 1" % fld("f_iterations"), "**%s:** —" % fld("f_analyzed_state"), "",
    "## %s" % sec("loop_log"), "", "### %s 1" % sec("an_iteration"), "",
    "#### %s" % sec("an_findings"), "",
    "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols),
    "| `AX-01` | x | %s (`MK3`) | x | 04-tasks | x |" % st("must_fix"), ""])
(c / "analyze").mkdir(parents=True, exist_ok=True)
(c / "analyze" / "analyze-report.md").write_text(report, encoding="utf-8")
def gate():
    f = ag.Findings()
    with contextlib.redirect_stdout(io.StringIO()):
        ag.check_report(c, report, f)
    msgs = [m for _, _, m in f.items]
    return (any(st("pass_training") in m and "/as-analyze" in m for m in msgs),
            any("implement-input-from-prev.md" in m and "AX-01" in m for m in msgs))
status_flag, handoff_before = gate()
(c / "implement-input-from-prev.md").write_text("- [ ] I01 — `AX-01` · x _(05-analyze)_\n", encoding="utf-8")
_, handoff_after = gate()
(c / "implement-input-from-prev.md").unlink()
_, phases, *_ = cs.analyze_cycle(c)
state = dict(phases).get(cs.ui("ph_analyze"))
print("status_flag=%s handoff_before=%s handoff_after=%s analyze_done=%s" % (
    status_flag, handoff_before, handoff_after, state == cs.DONE))
"""


def _an_training_accept(ctx):
    """The training `05` closes with `<status:pass_training>` when a `Must fix` stays open (E3, E4, E14).
    In a training installation the report gate takes the status, and asks that every open `Must fix`
    item is in `implement-input-from-prev.md`; `cycle-status.py` (and through it `phase-close.py`)
    sees the analysis as done. In a production installation the same report is an unknown status: the
    gate stops, the analysis stays in progress."""
    problems = []
    cyc = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x", vcs=False)
    env = dict(os.environ)
    for training, want in ((True, "status_flag=False handoff_before=True handoff_after=False analyze_done=True"),
                           (False, "status_flag=True handoff_before=False handoff_after=False analyze_done=False")):
        r = ctx.run([sys.executable, "-c", AN_TRAINING_PROBE, str(_ta_tools(ctx, training)), cyc], cwd=root,
                    env=env, stdin_devnull=True, timeout=120)
        out = (r.stdout.strip() + r.stderr.strip()[-300:])
        if want not in out:
            problems.append(f"{'training' if training else 'production'}: want `{want}`, got: {out}")
    return done(ctx, problems)


def _trr_flow(ctx):
    """A gyakorló kör-futtató (`training-round.py`): éles telepítésben minden alparancsa `exit 2`;
    gyakorló telepítésben a `close` a kör gépi adataiból és a review-ból zár — bukott teszt és `MF-01`
    → `exit 1`, a munkalista a két javítóval, a `SG-01` „nem javítjuk”; a 2. kör (csak egy bizonyítatlan
    DoD; a review az előző kör tételei közt `MF-01 — lezárva` sort hoz, ez nem nyitott Must fix) → `exit 3`, az
    előző kör `MF-01`-e lezárult; az `accept` után a záró kapu átenged, és a `cycle-status.py` a validálást DONE-nak mutatja
    (éles scriptekkel ugyanez IN PROGRESS)."""
    problems = []
    cyc = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x")
    gy, normal = _ta_tools(ctx, True), _ta_tools(ctx, False)
    env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        env.pop(k, None)
    run = lambda tools, *a: ctx.run([sys.executable, str(tools / "training-round.py"), *a], cwd=root,  # noqa: E731
                                    env=env, stdin_devnull=True, timeout=120)
    for sub in ("run", "close", "fix-begin", "accept"):
        expect(run(normal, sub, cyc), 2, "--training-mode", problems=problems, label=f"éles: {sub}")
    report = f"{cyc}/test-report/validate/validation-report.md"
    base = root / cyc / "test-report" / "validate"

    def open_round(n, items, review):
        r = ctx.run([sys.executable, str(gy / "round-log.py"), "open", report, "--type",
                     "full" if n == 1 else "quick", "--timestamp", f"2026-12-01 10:0{n}"], cwd=root, env=env,
                    stdin_devnull=True, timeout=60)
        expect(r, 0, problems=problems, label=f"a {n}. kör nyitása")
        rd = base / f"round-0{n}"
        rd.mkdir(parents=True, exist_ok=True)
        (rd / "training-round.json").write_text(json.dumps({"type": "full" if n == 1 else "quick", "round": n,
                                                            "items": items, "dod": []}), encoding="utf-8")
        if review is not None:
            (rd / "code-review.md").write_text(review, encoding="utf-8")
        return rd

    test_item = {"id": "test_a", "what": "bukott teszt (unit)", "fixer": "as-implement-fixer", "check": "pytest"}
    # a plugin-tétel szövege teljesen a munkalistába kerül (a Sonar lefedettségi tételének lényege a végén áll)
    long_text = "x" * 700 + " sonar.tests=src/test/java VÉGE"
    plugdir = base / "round-01" / "plugins" / "validate_scan"
    plugdir.mkdir(parents=True, exist_ok=True)
    (plugdir / "plugin-run-summary.json").write_text(json.dumps({"results": [
        {"instance": "02-sonar", "status": "FAIL_FIXABLE", "out_dir": "x",
         "items": [{"id": "qg:new_coverage", "text": long_text}]}]}), encoding="utf-8")
    sys.path.insert(0, str(gy))
    import importlib.util as _ilu
    _spec = _ilu.spec_from_file_location("_trr_mod", gy / "training-round.py")
    _mod = _ilu.module_from_spec(_spec)
    try:
        _spec.loader.exec_module(_mod)
        _bad, _items = _mod.plugin_items(base / "round-01")
        if not _items or not _items[0]["what"].endswith("VÉGE"):
            problems.append(f"a plugin-tétel szövege csonkolva: {(_items or [{}])[0].get('what', '')[-60:]!r}")
    except SystemExit:
        pass
    finally:
        sys.path.remove(str(gy))
    dod_item = {"id": "DoD-02", "what": "nincs bizonyíték", "fixer": "as-implement-fixer", "unproven": True}
    rd = open_round(1, [test_item], "## Must fix\n\n- **MF-01** — `src/a.py:3` — hiba\n\n## Suggested\n\n"
                                    "- **SG-01** — `src/a.py:9` — javaslat\n")
    # egy korábbi futásból ottmaradt, gépi adat nélküli `round-02/` mappa nem kör
    (base / "round-02" / "review-input").mkdir(parents=True)
    (base / "round-02" / "review-input" / "review.diff").write_text("x\n", encoding="utf-8")
    r = run(gy, "close", cyc)
    expect(r, 1, "validate-task.md", "as-review-fixer: MF-01", "as-implement-fixer: test_a", problems=problems,
           label="1. kör: javítás jön (az ottmaradt round-02 mellett is)")
    shutil.rmtree(base / "round-02")
    wl = (rd / "validate-task.md").read_text(encoding="utf-8") if (rd / "validate-task.md").is_file() else ""
    if "MF-01" not in wl or "test_a" not in wl or "SG-01" in wl:
        problems.append(f"a munkalista: {wl!r}")
    close1 = json.loads((rd / "close.json").read_text(encoding="utf-8"))
    sg = next((f for f in close1["findings"] if f["id"] == "SG-01"), {})
    if not str(sg.get("state", "")).startswith("nem javítjuk"):
        problems.append(f"az SG-01 állapota: {sg}")
    # a javítás: `fix-end --fixed` a javító sorával (`|` tagolás nélkül is); a fájlokat a kapu adja, az új
    # fájl a záró commit `--add`-jába kerül
    expect(run(gy, "fix-begin", cyc), 0, problems=problems, label="fix-begin")
    (root / "src").mkdir(exist_ok=True)
    (root / "src" / "fixed_new.py").write_text("x = 1\n", encoding="utf-8")
    r = run(gy, "fix-end", cyc, "--fixer", "as-implement-fixer", "--fixed", "FIXED: test_a — a fix written with a dash")
    expect(r, 0, "write-scope=", problems=problems, label="fix-end --fixed")
    items = json.loads((rd / "fix-items.json").read_text(encoding="utf-8")) if (rd / "fix-items.json").is_file() else {}
    if [i.get("id") for i in items.get("items", [])] != ["test_a"]:
        problems.append(f"a rövidített azonosító nem igazodott: {items}")
    if "src/fixed_new.py" not in json.loads((rd / "training-round.json").read_text(encoding="utf-8")).get("new_files", []):
        problems.append("az új fájl nincs a záró commit listáján")
    # a 2. kör review-ja az előző kör lezárt tételét a saját listájában sorolja — az nem nyitott Must fix
    rd2 = open_round(2, [dod_item], "## Az előző kör tételei\n\n- **MF-01** — lezárva: `src/a.py:3` javítva\n\n"
                                    "## Must fix\n\nNincs.\n\n## Suggested\n\n- **SG-02** — `src/a.py:4` — x\n")
    r = run(gy, "close", cyc)
    expect(r, 3, "accept", "DoD-02", problems=problems, label="2. kör: gyakorló elfogadás jön")
    close2 = json.loads((rd2 / "close.json").read_text(encoding="utf-8"))
    mf = next((f for f in close2["findings"] if f["id"] == "MF-01"), {})
    if not str(mf.get("state", "")).startswith("lezárult"):
        problems.append(f"az előző kör MF-01-e nem zárult le: {close2['findings']}")
    expect(run(gy, "accept", cyc), 0, "DoD-02", "--add src/fixed_new.py", problems=problems, label="az elfogadás")
    acc = json.loads((base / "training-accept.json").read_text(encoding="utf-8")) \
        if (base / "training-accept.json").is_file() else {}
    if acc.get("round") != 2 or "DoD-02" not in acc.get("items", []):
        problems.append(f"a training-accept.json: {acc}")
    # a `cycle-status.py` az elfogadott validálást DONE-nak mutatja (a ciklus a szabály szerint
    # továbbment); ugyanaz a rekord éles scriptekkel nem számít — ott a nyitott tétel IN PROGRESS
    for tools, want in ((gy, ("DONE", "KÉSZ")), (normal, ("IN PROGRESS", "FOLYAMATBAN"))):
        r = ctx.run([sys.executable, str(tools / "cycle-status.py"), cyc], cwd=root, env=env,
                    stdin_devnull=True, timeout=60)
        line = next((ln for ln in re.sub(r"\x1b\[[0-9;]*m", "", r.stdout).splitlines()
                     if "Validation + review" in ln or "Validálás + review" in ln), "")
        if not line.rstrip().endswith(want):
            problems.append(f"cycle-status ({'gyakorló' if tools == gy else 'éles'}): {line.strip()!r}, "
                            f"várt: {' / '.join(want)}")
    return done(ctx, problems)


def _trr_green(ctx):
    """A gyakorló kör-futtató zöld köre: tétel és Must fix nélkül a `close` `exit 0`, és a riport fejlécének
    végállapota `PASS` (nem marad „folyamatban”)."""
    problems = []
    cyc = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x")
    gy = _ta_tools(ctx, True)
    env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        env.pop(k, None)
    report = f"{cyc}/test-report/validate/validation-report.md"
    r = ctx.run([sys.executable, str(gy / "round-log.py"), "open", report, "--type", "full", "--timestamp",
                 "2026-12-01 10:01"], cwd=root, env=env, stdin_devnull=True, timeout=60)
    expect(r, 0, problems=problems, label="a kör nyitása")
    rd = root / cyc / "test-report" / "validate" / "round-01"
    rd.mkdir(parents=True, exist_ok=True)
    (rd / "training-round.json").write_text(json.dumps({"type": "full", "round": 1, "items": [], "dod": []}),
                                            encoding="utf-8")
    (rd / "code-review.md").write_text("## Must fix\n\nNincs.\n\n## Suggested\n\n- **SG-01** — `a.py:1` — x\n",
                                       encoding="utf-8")
    r = ctx.run([sys.executable, str(gy / "training-round.py"), "close", cyc], cwd=root, env=env,
                stdin_devnull=True, timeout=120)
    expect(r, 0, problems=problems, label="zöld kör")
    head = (root / report).read_text(encoding="utf-8").split("\n## ", 1)[0]
    status = next((l for l in head.splitlines() if "PASS" in l and "**" in l), None)
    if not status:
        problems.append(f"a riport fejlécében nincs PASS végállapot: {head[-500:]!r}")
    return done(ctx, problems)


def _trr_escalation(ctx):
    """A javító ESZKALÁCIÓ-val tér vissza (egyetlen `JAVÍTVA:` sor sincs): a `close` kiírja a javító kötött
    utasítását (a munkalista és a kör mappája); a `fix-end` `--fixed` nélkül `exit 3`, és az elfogadást
    mondja (nincs 2. kör)."""
    problems = []
    cyc = "specs/cycle-01-x"
    root = project(ctx, conventions(), cycle="cycle-01-x")
    gy = _ta_tools(ctx, True)
    env = dict(os.environ, **GIT_ENV)
    for k in CI_ENV_KEYS:
        env.pop(k, None)
    run = lambda *a: ctx.run([sys.executable, str(gy / "training-round.py"), *a], cwd=root, env=env,  # noqa: E731
                             stdin_devnull=True, timeout=120)
    report = f"{cyc}/test-report/validate/validation-report.md"
    ctx.run([sys.executable, str(gy / "round-log.py"), "open", report, "--type", "full", "--timestamp",
             "2026-12-01 10:01"], cwd=root, env=env, stdin_devnull=True, timeout=60)
    rd = root / cyc / "test-report" / "validate" / "round-01"
    rd.mkdir(parents=True, exist_ok=True)
    item = {"id": "02-sonar: qg:new_coverage", "what": "a lefedettség", "fixer": "as-implement-fixer", "check": "x"}
    (rd / "training-round.json").write_text(json.dumps({"type": "full", "round": 1, "items": [item], "dod": []}),
                                            encoding="utf-8")
    (rd / "code-review.md").write_text("## Must fix\n\nNincs.\n", encoding="utf-8")
    r = run("close", cyc)
    expect(r, 1, "validate-task.md", "Javító mód. Munkalista:", problems=problems, label="1. kör: javítás jön, kötött utasítással")
    expect(run("fix-begin", cyc), 0, problems=problems, label="fix-begin")
    r = run("fix-end", cyc, "--fixer", "as-implement-fixer")
    expect(r, 3, "accept", problems=problems, label="fix-end javított tétel nélkül")
    return done(ctx, problems)


TB_FIRST = "> [!CAUTION]\n> ❗ "


def _tb_head(root, rel, ref="HEAD"):
    return git(root, "show", f"{ref}:{rel}").stdout


def _tb_repo(ctx, cyc="cycle-01-x"):
    root = project(ctx, conventions(), cycle=cyc,
                   files={"specs/roadmap.md": "# Roadmap\n\n## Cycle 01 — x\n",
                          f"specs/{cyc}/spec.md": "# Spec\n", "src/app.py": "x = 1\n",
                          "docs-generated/a.md": "# Doksi\n", "specs/test-conventions.md": "# TC\n",
                          "README.md": "# Projekt\n", f"specs/{cyc}/notes.json": "{}\n"},
                   branch=f"feature/{cyc}")
    return root, f"specs/{cyc}"


def _tb_write(ctx):
    """Gyakorló telepítésben a `phase-commit.py` a commitba kerülő ciklus-fájlok elé beírja a
    blokkot, pontosan egyszer; a stage-be nem kerülő `specs/roadmap.md` érintetlen."""
    problems = []
    root, c = _tb_repo(ctx)
    tools = _tb_tools(ctx)
    (root / c / "spec.md").write_text("# Spec\n\nmódosítva\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c, "--no-close", tools=tools)
    spec = _tb_head(root, f"{c}/spec.md")
    if r.returncode != 0 or not spec.startswith(TB_FIRST) or spec.count("[!CAUTION]") != 1:
        problems.append(f"beírás: rc={r.returncode} — {spec[:120]!r} {(r.stdout + r.stderr).strip()[-200:]}")
    if not spec.split("\n\n", 1)[-1].startswith("# Spec"):
        problems.append(f"a blokk után nem az eredeti első sor áll: {spec[:200]!r}")
    if TB_FIRST in _tb_head(root, "specs/roadmap.md"):
        problems.append("a 02 commitja nem viszi a roadmapot, mégis blokkot kapott")
    return done(ctx, problems)


def _tb_idempotent(ctx):
    """Második commit után is pontosan egy blokk; egy kitörölt blokk a következő commitnál visszakerül."""
    problems = []
    root, c = _tb_repo(ctx)
    tools = _tb_tools(ctx)
    for i, text in enumerate(("# Spec\n\negy\n", None, None)):
        path = root / c / "spec.md"
        if text:
            path.write_text(text, encoding="utf-8")
        elif i == 1:
            path.write_text(path.read_text(encoding="utf-8") + "\nkettő\n", encoding="utf-8")
        else:
            body = path.read_text(encoding="utf-8").split("\n\n", 1)[1]
            path.write_text(body + "\nhárom\n", encoding="utf-8")
        r = _pcm(ctx, root, "--phase", "02", "--cycle", c, "--no-close", tools=tools)
        spec = _tb_head(root, f"{c}/spec.md")
        if r.returncode != 0 or spec.count("[!CAUTION]") != 1 or not spec.startswith(TB_FIRST):
            problems.append(f"{i + 1}. commit: rc={r.returncode} blokkok={spec.count('[!CAUTION]')} — "
                            f"{(r.stdout + r.stderr).strip()[-200:]}")
    return done(ctx, problems)


def _tb_off(ctx):
    """Nem gyakorló telepítésben a `phase-commit.py` és a `training_banner.py` semmit nem ír."""
    problems = []
    root, c = _tb_repo(ctx)
    tools = _tb_tools(ctx, training=False)
    (root / c / "spec.md").write_text("# Spec\n\nmódosítva\n", encoding="utf-8")
    r = _pcm(ctx, root, "--phase", "02", "--cycle", c, "--no-close", tools=tools)
    if r.returncode != 0 or "[!CAUTION]" in _tb_head(root, f"{c}/spec.md"):
        problems.append(f"phase-commit: rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    r = ctx.run([sys.executable, str(tools / "training_banner.py"), "specs", "conventions.md"], cwd=root,
                env=dict(os.environ, **GIT_ENV), stdin_devnull=True, timeout=60)
    if r.returncode != 0 or git(root, "status", "--porcelain").stdout.strip():
        problems.append(f"training_banner.py: rc={r.returncode}, a munkafa változott: "
                        f"{git(root, 'status', '--porcelain').stdout.strip()[:200]}")
    return done(ctx, problems)


def _tb_scope(ctx):
    """A hatókör: a ciklus `.md`-jei, a `specs/roadmap.md`, a `conventions.md` igen; a
    `docs-generated/`, a `specs/test-conventions.md`, a README, a nem Markdown és az ignorált fájl nem."""
    problems = []
    root, c = _tb_repo(ctx)
    tools = _tb_tools(ctx)
    (root / ".gitignore").write_text("specs/cycle-01-x/analyze/slices/\n", encoding="utf-8")
    (root / c / "analyze" / "slices").mkdir(parents=True)
    (root / c / "analyze" / "slices" / "s1.md").write_text("# szelet\n", encoding="utf-8")
    (root / c / "analyze" / "analyze-report.md").write_text("# Riport\n", encoding="utf-8")
    r = ctx.run([sys.executable, str(tools / "training_banner.py"), "specs", "docs-generated", "README.md",
                 "conventions.md"], cwd=root, env=dict(os.environ, **GIT_ENV), stdin_devnull=True, timeout=60)
    if r.returncode != 0:
        problems.append(f"rc={r.returncode} — {(r.stdout + r.stderr).strip()[-200:]}")
    want = {f"{c}/spec.md": True, f"{c}/analyze/analyze-report.md": True, "specs/roadmap.md": True,
            "conventions.md": True, "docs-generated/a.md": False, "specs/test-conventions.md": False,
            "README.md": False, f"{c}/notes.json": False, f"{c}/analyze/slices/s1.md": False}
    for rel, has in want.items():
        got = (root / rel).read_text(encoding="utf-8").startswith(TB_FIRST)
        if got != has:
            problems.append(f"{rel}: blokk={got}, várt={has}")
    return done(ctx, problems)


def _tb_gates(prefix):
    """A meglévő `<prefix>/*` kapu-esetek a blokkal: minden script-hívás előtt a hatókörbeli
    Markdown-fájlok elé kerül a gyakorló figyelmeztetés — az ítéletük (az esetek elvárásai) nem változhat."""
    def run(ctx):
        picked = [(n, f) for n, f in CASES if n.startswith(prefix + "/")]
        failed = []
        _TB.on, _TB.count = True, 0
        try:
            for i, (name, fn) in enumerate(picked):
                sub = _Sub(ctx, ctx.workdir / f"c{i:03d}")
                sub.workdir.mkdir(parents=True, exist_ok=True)
                try:
                    res = fn(sub)
                except Exception as exc:  # noqa: BLE001
                    res = Result("fail", f"kivétel: {exc!r}")
                if res.status != "pass":
                    failed.append(f"{name}: {res.reason}")
        finally:
            _TB.on = False
        for f in failed:
            ctx.log(f)
        if not picked:
            return Result("fail", f"nincs `{prefix}/*` eset")
        if not _TB.count:
            return Result("fail", f"a `{prefix}/*` esetek commitjaiba egyetlen blokk sem került — a próba üres")
        ctx.log(f"{len(picked)} eset, {_TB.count} fájl kapott blokkot a commitokban")
        return Result("fail", f"{len(failed)}/{len(picked)} eset a blokkal más ítéletet ad — első: {failed[0]}"[:300]) \
            if failed else Result("pass")
    return run


TB_GATE_SCRIPTS = ("analyze-gate-check", "validate-gate-check", "dod-check", "round-log", "cycle-status",
                   "phase-close", "main-ahead-check", "write-scope-check", "report-gate-check",
                   "failed-validation", "pr-round")

REQUIRED_SCRIPT_CASES = ("main-ahead-check", "git-preflight", "cycle-open", "phase-commit", "round-log",
                         "small-change-check", "list-format-check", "conventions-check", "review-diff", "cycle-ids",
                         "cycle-renumber", "plugin-run", "external-review-check", "alespec-cli",
                         "input-from-next")


CASES += [
    ("validate-gate-check/training-accept", _ta_accept),
    ("analyze-gate-check/t7-parallel-missing", _ag_t7_parallel_missing),
    ("training-accept/reader-inventory", _ta_reader_inventory),
    ("training-accept/readers-accept", _ta_readers_accept),
    ("training-accept/stopped", _ta_stopped),
    ("training-accept/analyze-pass-training", _an_training_accept),
    ("analyze-gate-check/training-stamp", _ag_training_stamp),
    ("analyze-gate-check/training-demote", _ag_training_demote),
    ("input-from-next/writer", _nx_writer),
    ("input-from-next/rule-texts", _nx_rule_texts),
    ("input-from-next/03b-entry-gate", _03b_entry_gate_texts),
    ("analyze-gate-check/tls-sources", _ag_tls_sources),
    ("analyze-gate-check/build-consumers", _ag_build_consumers),
    ("analyze-gate-check/plan-categories", _ag_plan_categories),
    ("cycle-status/branch-aware", _cs_branch_aware),
    ("training-round/flow", _trr_flow),
    ("training-round/green", _trr_green),
    ("training-round/escalation", _trr_escalation),
    ("tc8-gate-check/setup-marker", _tc8_setup_marker),
    ("phase-commit/training-banner-write", _tb_write),
    ("phase-commit/training-banner-idempotent", _tb_idempotent),
    ("phase-commit/training-banner-off", _tb_off),
    ("training-banner/scope", _tb_scope),
] + [(f"training-banner/gates-{name}", _tb_gates(name)) for name in TB_GATE_SCRIPTS]


# A `training-banner/gates-*` gyűjtő esetek egy-egy kapu-script ÖSSZES esetét futtatják sorban,
# egyetlen eset keretében: egyedül ~30 s, a teljes párhuzamos futás terhelése alatt viszont
# kifuthatnak a T0 alapkeretéből (300 s) — a list37 záró futása így bukott, az ítélet hibája nélkül.
TB_GATES_TIMEOUT = 900


def cases():
    return [Case(id=f"T0/scripts/{name}", layer="T0", run=fn,
                 timeout=TB_GATES_TIMEOUT if name.startswith("training-banner/gates-") else None)
            for name, fn in CASES]
