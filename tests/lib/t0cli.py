"""T0/scripts/alespec-cli — a projekt parancssora (`./alespec`, `alespec_cli.py`), token nélkül.

Az esetek egy friss telepítés gyökerében hívják a burkot (`./alespec …`), ahogy a fejlesztő:
a kilépő kódot, a projekt nyelvét és a javasolt parancsot mérik. A burok saját ágai (nincs
Python, nincs telepített platform) egy szűkített `PATH`-szal, illetve egy üres mappában futnak.
"""

import os
import shutil
import subprocess
from pathlib import Path

from .cases import Result
from .config import ROOT
from .t0scripts import GIT_ENV, done, expect, git

CLI_SRC = ROOT / "prompts" / "cli"


def install(ctx, project_lang="hu", platform="claude", sub="proj", prompt_lang=None, extra=()):
    """Egy friss telepítés (git-tárolóban, `main` ággal); (útvonal, hibaszöveg vagy None)."""
    from . import layout
    from .matrix import Combo
    dest = ctx.workdir / sub
    dest.mkdir(parents=True, exist_ok=True)
    if not (dest / ".git").exists():
        git(dest, "init", "-q", "-b", "main")
        (dest / "README.md").write_text("# demo\n", encoding="utf-8")
        git(dest, "add", "-A")
        git(dest, "commit", "-q", "-m", "init")
    res = layout.install(Combo(platform, prompt_lang or project_lang, project_lang), dest, extra_args=extra)
    if res.returncode != 0:
        return dest, f"a telepítés bukott (rc={res.returncode}): {(res.stdout + res.stderr)[-300:]}"
    return dest, None


def alespec(ctx, root, *args, env=None, timeout=120, entry="alespec"):
    full = dict(os.environ, **GIT_ENV)
    full.update(env or {})
    full.pop("ALESPEC_PROJECT", None)
    return ctx.run([str(Path(root) / entry), *args], cwd=root, env=full, stdin_devnull=True, timeout=timeout)


def _help(ctx):
    """`./alespec help` a projekt nyelvén, `exit 0`: a parancsok és a fázis-skillek (a skill neve, nem a
    mappáé); ismeretlen parancs `exit 2` a lista parancsával; argumentum nélkül a súgó."""
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    r = alespec(ctx, root, "help")
    expect(r, 0, "Parancsok:", "./alespec version", "./alespec gate", "/as-project-setup", "/as-write-spec",
           problems=problems, label="help (hu)")
    if "/as-00-project-setup" in r.stdout:
        problems.append("a súgó a skill mappájának nevét írja, nem a skill nevét")
    r = alespec(ctx, root)
    expect(r, 0, "Parancsok:", problems=problems, label="argumentum nélkül")
    r = alespec(ctx, root, "nincs-ilyen")
    expect(r, 2, "Ismeretlen parancs: nincs-ilyen", "./alespec help", problems=problems, label="ismeretlen parancs")
    en, err = install(ctx, "en", sub="proj-en")
    if err:
        return Result("fail", err)
    r = alespec(ctx, en, "help")
    expect(r, 0, "Commands:", "Phase and helper skills", problems=problems, label="help (en)")
    if "Parancsok" in r.stdout:
        problems.append("az angol projektben magyar a súgó")
    return done(ctx, problems)


def _wrapper_branches(ctx):
    """A burok ágai: Python nélkül egy sor a teendővel, `exit 2` (a projekt nyelvén); telepített
    platform nélkül `exit 2` a telepítő parancsával; a két burok byte-azonos a forrással."""
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    for name in ("alespec", "alespec.ps1"):
        if (root / name).read_bytes() != (CLI_SRC / name).read_bytes():
            problems.append(f"a telepített `{name}` eltér a forrástól")
    if not os.access(root / "alespec", os.X_OK):
        problems.append("az `alespec` nem futtatható")
    tools = ctx.workdir / "bin"
    tools.mkdir()
    for tool in ("bash", "dirname", "grep", "env"):
        found = shutil.which(tool)
        if found:
            os.symlink(found, tools / tool)
    r = alespec(ctx, root, "help", env={"PATH": str(tools)})
    expect(r, 2, "Python 3.9", "./alespec help", problems=problems, label="Python nélkül")
    if len([ln for ln in (r.stdout + r.stderr).splitlines() if ln.strip()]) != 1:
        problems.append(f"Python nélkül nem egy sor: {r.stdout + r.stderr!r}")
    empty = ctx.workdir / "empty"
    empty.mkdir()
    shutil.copy2(CLI_SRC / "alespec", empty / "alespec")
    r = alespec(ctx, empty, "help")
    expect(r, 2, "install.sh --platform", problems=problems, label="platform nélkül")
    return done(ctx, problems)


def _level1(ctx):
    """Az 1. szint parancsai egy-egy hívással (`version`, `status`, `gate`, `export-doc`, `tls`), a
    projekt nyelvén: a hívott script kódja és kimenete jön vissza."""
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    r = alespec(ctx, root, "version")
    expect(r, 0, "ale-spec", "telepítve", problems=problems, label="version")
    r = alespec(ctx, root, "version", "--verify")
    expect(r, 0, "ép", problems=problems, label="version --verify")
    (root / "specs" / "cycle-01-demo").mkdir(parents=True)
    r = alespec(ctx, root, "status", "cycle-01-demo")
    expect(r, 0, "cycle-01-demo", problems=problems, label="status")
    r = alespec(ctx, root, "gate", "--skill", "write-spec")
    if r.returncode not in (0, 1) or "Traceback" in r.stdout + r.stderr:
        problems.append(f"gate: rc={r.returncode} — {(r.stdout + r.stderr)[-200:]}")
    r = alespec(ctx, root, "export-doc", "--help")
    expect(r, 0, "export-doc.py", problems=problems, label="export-doc --help")
    r = alespec(ctx, root, "tls", "--help")
    expect(r, 0, "--hosts", problems=problems, label="tls --help")
    return done(ctx, problems)


def _shared_file(ctx):
    """A két burok megosztott keretfájl: egy második platform telepítése nem lát ütközést (mindkét
    nyilvántartásban ott van), egy platform eltávolítása után a két fájl marad, az utolsóé után nem."""
    from . import layout
    from .matrix import Combo
    import json
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    r = layout.install(Combo("cursor", "hu", "hu"), root)
    if r.returncode != 0:
        return Result("fail", f"a második platform telepítése bukott: {(r.stdout + r.stderr)[-300:]}")
    for reg in (".claude/alespec-install.json", ".cursor/alespec-install.json"):
        files = json.loads((root / reg).read_text(encoding="utf-8")).get("files", {})
        for name in ("alespec", "alespec.ps1"):
            if name not in files:
                problems.append(f"`{name}` nincs a `{reg}` fájllistájában")
    r = layout.install(Combo("cursor", "hu", "hu"), root, extra_args=("--uninstall",))
    if r.returncode != 0:
        problems.append(f"a cursor eltávolítása bukott: {(r.stdout + r.stderr)[-300:]}")
    for name in ("alespec", "alespec.ps1"):
        if not (root / name).is_file():
            problems.append(f"egy platform eltávolítása után a `{name}` eltűnt")
    r = alespec(ctx, root, "help")
    expect(r, 0, "Parancsok:", problems=problems, label="help a maradék platformmal")
    r = layout.install(Combo("claude", "hu", "hu"), root, extra_args=("--uninstall",))
    for name in ("alespec", "alespec.ps1"):
        if (root / name).exists():
            problems.append(f"az utolsó platform eltávolítása után a `{name}` megmaradt")
    return done(ctx, problems)


CASES = [
    ("alespec-cli/help", _help),
    ("alespec-cli/wrapper-branches", _wrapper_branches),
    ("alespec-cli/level1", _level1),
    ("alespec-cli/shared-file", _shared_file),
]
