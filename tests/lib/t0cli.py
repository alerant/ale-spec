"""T0/scripts/alespec-cli — a projekt parancssora (`./alespec`, `alespec_cli.py`), token nélkül.

Az esetek egy friss telepítés gyökerében hívják a burkot (`./alespec …`), ahogy a fejlesztő:
a kilépő kódot, a projekt nyelvét és a javasolt parancsot mérik. A burok saját ágai (nincs
Python, nincs telepített platform) egy szűkített `PATH`-szal, illetve egy üres mappában futnak.
"""

import os
import re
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


# ── a plugin-parancsok (`./alespec plugin …`) ───────────────────────────────────

FACTORY_CODES = ("agent", "command", "confluence-docbridge", "gitleaks", "jira", "knowledge-base", "mcp", "semgrep",
                 "sonar-local", "sonar-remote", "testmo", "trivy-fs", "webhook", "zap")

# kódonként egy válaszfájl (a többi kérdésre a `--yes` alapértéke)
ANSWERS = {
    "agent": {"file:instructions": "Check that the changelog names the change.", "subagent": "low",
              "@run": "validate_scan"},
    "command": {"cmd": "true"},
    "confluence-docbridge": {"identifier": "ATLASSIAN", "use": "both",
                             "conventions:lld": ["https://x.atlassian.net/wiki/spaces/D/pages/1/LLD"],
                             "conventions:publish": "https://x.atlassian.net/wiki/spaces/D/pages/9/Docs"},
    "gitleaks": {},
    "jira": {"identifier": "ATLASSIAN", "role": "follow", "base_url": "https://x.atlassian.net",
             "project_key": "DEMO"},
    "knowledge-base": {"server": "atlassian", "tools": "searchConfluence", "@run": "spec_sources"},
    "mcp": {"file:instructions": "Check the changed API endpoints.", "server": "atlassian", "tools": ["getPage"],
            "@run": "validate_scan"},
    "semgrep": {"config": "p/ci"},
    "sonar-local": {},
    "sonar-remote": {"host": "sonar.example.com", "project_key": "demo"},
    "testmo": {"use": "both", "instance": "https://acme.testmo.net", "project_id": "12"},
    "trivy-fs": {},
    "webhook": {"@run": "after_merge"},
    "zap": {"target_url": "http://localhost:8080"},
}


def _with_codes(ctx, codes, sub="proj"):
    """Egy friss telepítés a megadott plugin-kódokkal (`install-plugin.sh`); (útvonal, hiba)."""
    root, err = install(ctx, "hu", sub=sub)
    if err:
        return root, err
    missing = [c for c in codes if not (root / ".claude" / "scripts" / "plugins" / c).is_dir()]
    if missing:
        r = ctx.run([str(ROOT / "install-plugin.sh"), *missing, "--path", str(root)], cwd=ROOT,
                    stdin_devnull=True, timeout=600)
        if r.returncode != 0:
            return root, f"az install-plugin bukott (rc={r.returncode}): {(r.stdout + r.stderr)[-300:]}"
    return root, None


def _cfg(root, name):
    import json
    return json.loads((root / ".alespec-plugins" / name / "config.json").read_text(encoding="utf-8"))


def _answers_file(ctx, name, data):
    import json
    path = ctx.workdir / f"answers-{name}.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def _plugin_setup_all(ctx):
    """Mind a 14 gyári kódra egy `setup --answers … --yes` végigfutás: `exit 0`, a példányok a
    `plugin_loader.py show`-n átmennek, a fán nincs hibás sor; a `jira` „forrás és léptetés”
    válasza három példány (olvasás, léptetés a térképpel, Done a merge után) azonos titok-nevekkel
    (E2); a `confluence-docbridge` a félkész `conventions.md`-be írja a saját sorait; titok-érték
    sehol."""
    problems = []
    root, err = _with_codes(ctx, FACTORY_CODES)
    if err:
        return Result("fail", err)
    for code in FACTORY_CODES:
        r = alespec(ctx, root, "plugin", "setup", code, "--answers", str(_answers_file(ctx, code, ANSWERS[code])),
                    "--yes", "--no-check")
        expect(r, 0, "✓", problems=problems, label=f"setup {code}")
    names = sorted(p.name for p in (root / ".alespec-plugins").iterdir() if p.is_dir())
    if len(names) != 18:
        problems.append(f"18 példány várt, van {len(names)}: {names}")
    for name in names:
        r = ctx.run(["python3", str(root / ".claude/scripts/plugin_loader.py"), "show", name], cwd=root,
                    stdin_devnull=True)
        if r.returncode != 0:
            problems.append(f"`show {name}` rc={r.returncode}: {(r.stdout + r.stderr)[-200:]}")
    r = alespec(ctx, root, "plugin", "list")
    if r.returncode != 0 or "✗" in r.stdout:
        problems.append(f"a fán hibás sor: {r.stdout[-400:]}")
    jira = [n for n in names if "-jira-" in n]
    if [n.split("-", 1)[1] for n in jira] != ["jira-read", "jira-move", "jira-done"]:
        problems.append(f"a `jira` példányai: {jira}")
    else:
        read, move, done_ = (_cfg(root, n) for n in jira)
        s = [c["plugin_settings"] for c in (read, move, done_)]
        if {x["token_env"] for x in s} != {"ATLASSIAN_TOKEN"} or {x["user_env"] for x in s} != {"ATLASSIAN_USER"}:
            problems.append("a `jira` példányainak titok-nevei nem azonosak")
        if s[0]["operation"] != "read" or s[1]["operation"] != "transition" or s[2]["transition"] != "Done":
            problems.append("a `jira` példányainak műveletei hibásak")
        if s[1]["transition_map"].get("after_create_pr") != "In Human Review" or s[2]["transition_map"] \
                or s[0]["transition_map"]:
            problems.append("a léptető térkép nem csak a `jira-move` példányé")
        if [e["point"] for e in done_["run"]] != ["after_merge"] or not s[2]["skip_in_ci"]:
            problems.append("a Done-példány nem az `after_merge`-en, `skip_in_ci`-vel áll")
    conv = (root / "conventions.md").read_text(encoding="utf-8") if (root / "conventions.md").is_file() else ""
    for needle in ("**Setup state:** plugins-only", "**Konvenciók formátuma:**", "## Projekt referenciák",
                   "- **LLD (Low Level Design):** https://x.atlassian.net/wiki/spaces/D/pages/1/LLD",
                   "- **Generált dokumentumok a Confluence-ben:** https://x.atlassian.net/wiki/spaces/D/pages/9/Docs"):
        if needle not in conv:
            problems.append(f"a félkész `conventions.md`-ből hiányzik: {needle}")
    for name in ("01-agent", "10-mcp"):
        if not (root / ".alespec-plugins" / name / "instructions.md").is_file():
            problems.append(f"`{name}`: nincs `instructions.md`")
    if (root / ".alespec-secrets").exists() and any((root / ".alespec-secrets").iterdir()):
        text = "".join(f.read_text(encoding="utf-8") for f in (root / ".alespec-secrets").glob("*.env"))
        if re.search(r"^[A-Z_]+=\S", text, re.M):
            problems.append("a titok-fájlba érték került")
    return done(ctx, problems)


def _plugin_manage(ctx):
    """`enable`, `disable`, `rename`, `delete` a fán látszik (E4); a `delete` megerősítés nélkül nem
    töröl (`exit 2`), `--yes`-szel töröl, és kiírja a gazdátlan titok-neveket; a hibás hívások
    `exit 2`-vel, a teendővel."""
    problems = []
    root, err = _with_codes(ctx, ("jira", "command"))
    if err:
        return Result("fail", err)
    r = alespec(ctx, root, "plugin", "setup", "jira", "--answers",
                str(_answers_file(ctx, "jira", ANSWERS["jira"])), "--yes", "--no-check")
    expect(r, 0, problems=problems, label="setup jira")
    r = alespec(ctx, root, "plugin", "disable", "03-jira-done")
    expect(r, 0, "kikapcsolva", problems=problems, label="disable")
    r = alespec(ctx, root, "plugin", "list")
    if not re.search(r"03-jira-done .*kikapcsolva", r.stdout):
        problems.append("a kikapcsolt példány nem látszik a fán")
    r = alespec(ctx, root, "plugin", "enable", "03-jira-done")
    expect(r, 0, "bekapcsolva", problems=problems, label="enable")
    r = alespec(ctx, root, "plugin", "rename", "03-jira-done", "jira-close")
    expect(r, 0, "03-jira-close", problems=problems, label="rename")
    r = alespec(ctx, root, "plugin", "rename", "03-jira-close", "05-other")
    expect(r, 2, "sorszám", problems=problems, label="rename más sorszámmal")
    r = alespec(ctx, root, "plugin", "list")
    if "03-jira-close" not in r.stdout or "03-jira-done" in r.stdout:
        problems.append("az átnevezés nem látszik a fán")
    r = alespec(ctx, root, "plugin", "delete", "03-jira-close")
    expect(r, 2, "--yes", problems=problems, label="delete megerősítés nélkül")
    if not (root / ".alespec-plugins" / "03-jira-close").is_dir():
        problems.append("a megerősítés nélküli `delete` törölt")
    r = alespec(ctx, root, "plugin", "delete", "03-jira-close", "--yes")
    expect(r, 0, "törölve", problems=problems, label="delete --yes")
    if "Gazdátlan" in r.stdout:
        problems.append("közös titok-nevet gazdátlannak írt")
    alespec(ctx, root, "plugin", "delete", "01-jira-read", "--yes")
    r = alespec(ctx, root, "plugin", "delete", "02-jira-move", "--yes")
    expect(r, 0, "Gazdátlan", "ATLASSIAN_TOKEN", "ATLASSIAN_USER", ".alespec-secrets/local.env",
           problems=problems, label="az utolsó példány törlése")
    r = alespec(ctx, root, "plugin", "setup", "zap", "--yes")
    expect(r, 2, "install-plugin.sh zap --path", problems=problems, label="nem telepített kód")
    r = alespec(ctx, root, "plugin", "setup", "command")
    expect(r, 2, "Megválaszolatlan", "--yes", problems=problems, label="válasz nélkül, nem terminálban")
    r = alespec(ctx, root, "plugin", "setup", "command", "--set", "cmdx=1", "--yes")
    expect(r, 2, "Ismeretlen válasz-kulcs: cmdx", problems=problems, label="ismeretlen kulcs")
    r = alespec(ctx, root, "plugin", "setup", "command", "--set", "cmd=true", "--set", "@run=validate_scn", "--yes")
    expect(r, 2, "validate_scan", problems=problems, label="elírt pont")
    if (root / ".alespec-plugins").is_dir() and any(p.is_dir() for p in (root / ".alespec-plugins").iterdir()):
        problems.append("hibás hívás után példány maradt")
    r = alespec(ctx, root, "plugin", "frob")
    expect(r, 2, "./alespec plugin help", problems=problems, label="ismeretlen alparancs")
    r = alespec(ctx, root, "plugin")
    expect(r, 0, "plugin setup", "plugin delete", "install-plugin.sh", problems=problems, label="plugin súgó")
    return done(ctx, problems)


def _plugin_update_set(ctx):
    """`update <példány> --set k=v --yes` csak a `k` kulcsot írja át, a többi érték marad, a végén
    a `check` fut (E15); a válaszfájlos `update` a meg nem válaszolt kulcsokat a meglévő értéken hagyja."""
    problems = []
    root, err = _with_codes(ctx, ("command", "jira"))
    if err:
        return Result("fail", err)
    r = alespec(ctx, root, "plugin", "setup", "command", "--name", "lint", "--set", "cmd=true",
                "--set", "@run=implement_check", "--set", "where=local", "--yes")
    expect(r, 0, "01-lint: PASS", problems=problems, label="setup + check")
    before = _cfg(root, "01-lint")
    r = alespec(ctx, root, "plugin", "update", "01-lint", "--set", "cmd=true --version", "--yes")
    expect(r, 0, "— check: 01-lint", "01-lint: PASS", problems=problems, label="update --set")
    after = _cfg(root, "01-lint")
    if after["plugin_settings"]["cmd"] != "true --version":
        problems.append(f"a `cmd` nem változott: {after['plugin_settings']['cmd']!r}")
    rest_b = {k: v for k, v in before["plugin_settings"].items() if k != "cmd"}
    rest_a = {k: v for k, v in after["plugin_settings"].items() if k != "cmd"}
    if rest_a != rest_b or after["run"] != before["run"]:
        problems.append(f"az `update --set` más kulcsot is átírt: {before} → {after}")
    alespec(ctx, root, "plugin", "setup", "jira", "--answers", str(_answers_file(ctx, "jira", ANSWERS["jira"])),
            "--yes", "--no-check")
    path = _answers_file(ctx, "upd", {"transition_map.after_create_pr": "In Review"})
    r = alespec(ctx, root, "plugin", "update", "03-jira-move", "--answers", str(path), "--no-check")
    expect(r, 0, problems=problems, label="update --answers")
    s = _cfg(root, "03-jira-move")["plugin_settings"]
    if s["transition_map"].get("after_create_pr") != "In Review" or s["project_key"] != "DEMO" \
            or s["token_env"] != "ATLASSIAN_TOKEN":
        problems.append(f"a válaszfájlos `update` hibás: {s}")
    return done(ctx, problems)


CASES = [
    ("alespec-cli/help", _help),
    ("alespec-cli/wrapper-branches", _wrapper_branches),
    ("alespec-cli/level1", _level1),
    ("alespec-cli/shared-file", _shared_file),
    ("alespec-cli/plugin-setup-all", _plugin_setup_all),
    ("alespec-cli/plugin-manage", _plugin_manage),
    ("alespec-cli/plugin-update-set", _plugin_update_set),
]
