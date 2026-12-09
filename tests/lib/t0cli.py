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
    full["ALESPEC_NO_MODEL"] = "1"          # a T0 valódi modellt sosem hív; a modell-esetek csonkkal futnak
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


# ── az alapértelmezett ágens és a modellhívás (`./alespec agent`, `agent_call.py`) ─────────────

PLATFORM_SECTION = {"claude": "claude", "antigravity": "antigravity", "codex": "codex", "copilot": "copilot",
                    "cursor": "cursor"}
PLATFORM_BASE = {"claude": ".claude", "antigravity": ".agents", "codex": ".codex", "copilot": ".github",
                 "cursor": ".cursor"}

STUB = """#!/usr/bin/env python3
import json, os, sys
d = os.environ["STUB_DIR"]
task = os.environ.get("ALESPEC_AGENT_TASK", "")
out = os.environ.get("ALESPEC_AGENT_OUT")
log = os.path.join(d, "calls.log")
with open(log, "a", encoding="utf-8") as f:
    f.write(json.dumps({"bin": os.path.basename(sys.argv[0]), "argv": sys.argv[1:], "task": task}) + "\\n")
plan = json.load(open(os.path.join(d, "plan.json"), encoding="utf-8"))
seq = plan.get(task) or []
n = sum(1 for line in open(log, encoding="utf-8") if json.loads(line)["task"] == task)
if seq and out:
    content = seq[min(n, len(seq)) - 1]
    if content is not None:
        open(out, "w", encoding="utf-8").write(content)
"""


def _stub(ctx, plan, bins=("claude", "codex")):
    """Ál-ágens a valódi CLI helyett: (env, a hívások listáját adó függvény)."""
    import json
    d = ctx.workdir / "stub"
    d.mkdir(exist_ok=True)
    (d / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
    (d / "calls.log").write_text("", encoding="utf-8")
    for b in bins:
        (d / b).write_text(STUB, encoding="utf-8")
        (d / b).chmod(0o755)
    env = {"STUB_DIR": str(d), "PATH": f"{d}{os.pathsep}{os.environ.get('PATH', '')}", "ALESPEC_NO_MODEL": ""}

    def calls():
        return [json.loads(x) for x in (d / "calls.log").read_text(encoding="utf-8").splitlines() if x.strip()]
    return env, calls


def _registry(root, platform):
    import json
    return json.loads((root / PLATFORM_BASE[platform] / "alespec-install.json").read_text(encoding="utf-8"))


def _ci_agent_registry(ctx):
    """Minden platform nyilvántartásában ott a `ci_agent` (a `models.json` `<platform>.ci_agent`
    értéke; `@inherit` → `null`), a Codexé is; a `--default-agent` egy nem telepített platformra a
    telepítés előtt megáll, ismeretlen értékre a burok `exit 2`."""
    import json
    from . import layout
    from .matrix import Combo
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    models = json.loads((ROOT / "prompts" / "models.json").read_text(encoding="utf-8"))
    for plat in ("antigravity", "codex", "copilot", "cursor"):
        r = layout.install(Combo(plat, "hu", "hu"), root)
        if r.returncode != 0:
            problems.append(f"{plat} telepítése bukott: {(r.stdout + r.stderr)[-300:]}")
    for plat in PLATFORM_SECTION:
        want = models[PLATFORM_SECTION[plat]].get("ci_agent") or {}
        model = want.get("model")
        model = None if model in (None, "", "@inherit", "inherit") else model
        got = _registry(root, plat).get("ci_agent")
        if got != {"model": model, "effort": want.get("effort") or None}:
            problems.append(f"{plat}: a nyilvántartás `ci_agent`-je {got}, várt {{model: {model}, effort: {want.get('effort')}}}")
    r = layout.install(Combo("claude", "hu", "hu"), root, extra_args=("--default-agent", "nincs"))
    if r.returncode != 2 or "Unknown default agent" not in r.stdout + r.stderr:
        problems.append(f"ismeretlen --default-agent: rc={r.returncode} {(r.stdout + r.stderr)[-200:]}")
    other, err = install(ctx, "hu", sub="only-claude")
    if err:
        return Result("fail", err)
    r = layout.install(Combo("claude", "hu", "hu"), other, extra_args=("--default-agent", "codex"))
    if r.returncode == 0 or "is not installed in this project" not in r.stdout + r.stderr:
        problems.append(f"nem telepített --default-agent: rc={r.returncode} {(r.stdout + r.stderr)[-200:]}")
    return done(ctx, problems)


def _agent_default(ctx):
    """Az alapértelmezett ágens (E5, E17): egy platformnál az a forrás nélküli alap; a második
    platform `--default-agent`-tel kérdés nélkül ír; `./alespec agent show` a választást írja; a
    `.alespec-env/agent.local.env`-t a `git check-ignore` kihagyottnak méri; `agent set` vált,
    nem telepített platformra `exit 2`."""
    from . import layout
    from .matrix import Combo
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    r = alespec(ctx, root, "agent", "show")
    expect(r, 0, "Alapértelmezett ágens: claude", "az első telepített platform", "claude-sonnet-5-5",
           problems=problems, label="agent show (egy platform)")
    r = layout.install(Combo("cursor", "hu", "hu"), root, extra_args=("--default-agent", "cursor"))
    if r.returncode != 0:
        return Result("fail", f"a cursor telepítése bukott: {(r.stdout + r.stderr)[-300:]}")
    env_file = root / ".alespec-env" / "agent.local.env"
    if not env_file.is_file() or "ALESPEC_DEFAULT_AGENT=cursor" not in env_file.read_text(encoding="utf-8"):
        problems.append("a --default-agent nem írta az agent.local.env-et")
    if git(root, "check-ignore", "-q", ".alespec-env/agent.local.env").returncode != 0:
        problems.append("az agent.local.env nincs kihagyva (git check-ignore)")
    if git(root, "check-ignore", "-q", ".alespec-env/README.md").returncode == 0:
        problems.append("a .alespec-env/ többi része is kimaradt a gitből")
    r = alespec(ctx, root, "agent", "show")
    expect(r, 0, "Alapértelmezett ágens: cursor", "a te választásod", "További telepített platform: claude",
           problems=problems, label="agent show (választás)")
    r = alespec(ctx, root, "agent", "set", "claude")
    expect(r, 0, "✓ Az alapértelmezett ágens: claude", problems=problems, label="agent set claude")
    r = alespec(ctx, root, "agent")
    expect(r, 0, "Alapértelmezett ágens: claude", problems=problems, label="agent (show)")
    r = alespec(ctx, root, "agent", "set", "codex")
    expect(r, 2, "claude, cursor", problems=problems, label="agent set nem telepítettre")
    return done(ctx, problems)


def _agent_model_calls(ctx):
    """A modellhívás ál-ágenssel (E6, E16): M8 hibás kimenet kétszer → az `instructions.md` a
    sablonból, a fejlesztő mondataival, `exit 0`; M8 jó kimenet → a modell szövege; M10 hibás
    kimenet kétszer → a kérdések egyenként (a válaszfájllal `exit 0`), jó kimenet → a javasolt
    válaszok (egy olvasó `jira` példány); Codex alapértelmezett ágensnél a `codex exec` a
    nyilvántartás `ci_agent` modelljével."""
    import json
    from . import layout
    from .matrix import Combo
    problems = []
    root, err = _with_codes(ctx, ("jira",))
    if err:
        return Result("fail", err)
    sentences = "Nézd meg, hogy a módosított végpontok megfelelnek-e az API-szabványnak."
    base = {"server": "atlassian", "tools": ["getPage"], "@run": "validate_scan", "file:instructions": sentences}
    env, calls = _stub(ctx, {"instructions": ["nem json", "{\"task\": \"\"}"]})
    r = alespec(ctx, root, "plugin", "setup", "mcp", "--answers", str(_answers_file(ctx, "m8a", base)), "--yes",
                "--no-check", env=env)
    expect(r, 0, "a tartalék jön", "a sablonból", problems=problems, label="M8 tartalék")
    ins = root / ".alespec-plugins" / "01-mcp" / "instructions.md"
    if not ins.is_file() or sentences not in ins.read_text(encoding="utf-8"):
        problems.append("M8 tartalék: az instructions.md nem a fejlesztő mondataival készült")
    if len([c for c in calls() if c["task"] == "instructions"]) != 2:
        problems.append(f"M8: nem két próba: {calls()}")
    env, calls = _stub(ctx, {"instructions": ["{\"task\": \"Check every changed endpoint against the API standard.\"}"]})
    r = alespec(ctx, root, "plugin", "setup", "mcp", "--answers", str(_answers_file(ctx, "m8b", base)), "--yes",
                "--no-check", env=env)
    expect(r, 0, "A modell javaslata", problems=problems, label="M8 jó kimenet")
    ins = root / ".alespec-plugins" / "02-mcp" / "instructions.md"
    if not ins.is_file() or "Check every changed endpoint" not in ins.read_text(encoding="utf-8"):
        problems.append("M8: az instructions.md nem a modell szövegét hordozza")
    claude_argv = calls()[0]["argv"] if calls() else []
    for needle in ("-p", "--permission-mode", "acceptEdits", "--model", "claude-sonnet-5-5", "--effort", "medium"):
        if needle not in claude_argv:
            problems.append(f"a claude-hívásból hiányzik: {needle} ({claude_argv[1:]})")
    minimal = {"base_url": "https://x.atlassian.net", "project_key": "DEMO", "identifier": "ATLASSIAN"}
    env, calls = _stub(ctx, {"answers": ["{}", "{\"answers\": {\"role\": \"nincs-ilyen\"}}"]})
    r = alespec(ctx, root, "plugin", "setup", "jira", "csak olvassuk a jegyeket", "--answers",
                str(_answers_file(ctx, "m10a", minimal)), "--yes", "--no-check", env=env)
    expect(r, 0, "a kérdések egyenként", problems=problems, label="M10 tartalék")
    env, calls = _stub(ctx, {"answers": [json.dumps({"answers": {"role": "source", "base_url": "https://y.atlassian.net",
                                                                  "identifier": "JIRA_Y"}})]})
    r = alespec(ctx, root, "plugin", "setup", "jira", "csak forrásnak kell, a y szerveren", "--yes", "--no-check",
                env=env)
    expect(r, 0, "A modell javaslata", "role = source", problems=problems, label="M10 jó kimenet")
    new = sorted(p.name for p in (root / ".alespec-plugins").iterdir() if p.is_dir() and "jira" in p.name)[-1:]
    if not new or not new[0].endswith("-jira-read"):
        problems.append(f"M10: nem egy olvasó példány lett: {new}")
    else:
        s = _cfg(root, new[0])["plugin_settings"]
        if s["base_url"] != "https://y.atlassian.net" or s["token_env"] != "JIRA_Y_TOKEN":
            problems.append(f"M10: a javasolt válaszok nem kerültek a configba: {s}")
    r = layout.install(Combo("codex", "hu", "hu"), root, extra_args=("--default-agent", "codex"))
    if r.returncode != 0:
        return Result("fail", f"a codex telepítése bukott: {(r.stdout + r.stderr)[-300:]}")
    env, calls = _stub(ctx, {"instructions": ["{\"task\": \"Check the endpoints.\"}"]})
    r = alespec(ctx, root, "plugin", "setup", "mcp", "--answers", str(_answers_file(ctx, "m8c", base)), "--yes",
                "--no-check", env=env)
    expect(r, 0, problems=problems, label="M8 a Codexszel")
    got = [c for c in calls() if c["bin"] == "codex"]
    argv = got[0]["argv"] if got else []
    models = json.loads((ROOT / "prompts" / "models.json").read_text(encoding="utf-8"))["codex"]["ci_agent"]
    for needle in ("exec", "--sandbox", "workspace-write", "--skip-git-repo-check", "-C", "-m", models["model"],
                   f'model_reasoning_effort="{models["effort"]}"'):
        if needle not in argv:
            problems.append(f"a codex exec hívásból hiányzik: {needle} ({argv[:-1]})")
    # M9 a Codexszel: a háttér-munkamenete nem látja a projekt MCP-szervereit (mérve) → nincs
    # eszközlista-hívás, a kézi lista jön (a meg nem válaszolt kérdés `--yes`-szel is hiányzó válasz)
    env, calls = _stub(ctx, {"tools": ["{\"server_visible\": true, \"tools\": [\"getPage\"]}"],
                             "instructions": ["{\"task\": \"Check the endpoints.\"}"]})
    no_tools = {k: v for k, v in base.items() if k != "tools"}
    r = alespec(ctx, root, "plugin", "setup", "mcp", "--answers", str(_answers_file(ctx, "m9c", no_tools)), "--yes",
                "--no-check", env=env)
    if "nem látja a projekt MCP-szervereit" not in r.stdout + r.stderr:
        problems.append(f"M9 a Codexszel: nincs a kézi lista oka: {(r.stdout + r.stderr)[-400:]}")
    if [c for c in calls() if c["task"] == "tools"]:
        problems.append("M9 a Codexszel: mégis volt eszközlista-hívás")
    return done(ctx, problems)


def _agent_m9_tty(ctx):
    """M9 terminálban, ál-ágenssel (E16): hibás kimenet kétszer → a kézi lista (a kérdés),
    `exit 0`; jó kimenet → a modell listája az alapérték (Enter elfogadja)."""
    import pty
    import select
    import time
    problems = []
    root, err = _with_codes(ctx, ("knowledge-base",))
    if err:
        return Result("fail", err)

    def run_pty(env, keys):
        full = dict(os.environ, **GIT_ENV, **env)
        full.pop("ALESPEC_PROJECT", None)
        pid, fd = pty.fork()
        if pid == 0:
            os.chdir(root)
            os.execvpe(str(root / "alespec"), [str(root / "alespec"), "plugin", "setup", "knowledge-base",
                                                "--set", "server=atlassian", "--set", "@run=spec_sources",
                                                "--no-check"], full)
        out = b""
        end = time.time() + 60
        sent = 0
        while time.time() < end:
            r, _, _ = select.select([fd], [], [], 0.3)
            if r:
                try:
                    chunk = os.read(fd, 4096)
                except OSError:
                    break
                if not chunk:
                    break
                out += chunk
            elif sent < len(keys) and b"> " in out[-200:]:
                os.write(fd, keys[sent])
                sent += 1
        _p, status = os.waitpid(pid, 0)
        return os.waitstatus_to_exitcode(status), out.decode("utf-8", "replace")

    env, calls = _stub(ctx, {"tools": ["x", "{\"server_visible\": false, \"tools\": []}"]})
    rc, out = run_pty(env, [b"searchConfluence\n"] + [b"\n"] * 12)
    if rc != 0 or "kézzel add meg" not in out:
        problems.append(f"M9 tartalék: rc={rc} {out[-600:]}")
    elif _cfg(root, "01-knowledge-base")["plugin_settings"]["tools"] != ["searchConfluence"]:
        problems.append("M9 tartalék: a kézi lista nem került a configba")
    env, calls = _stub(ctx, {"tools": ["{\"server_visible\": true, \"tools\": [\"mcp__atlassian__search\", \"getPage\"]}"]})
    rc, out = run_pty(env, [b"\n"] * 12)
    if rc != 0:
        problems.append(f"M9 jó kimenet: rc={rc} {out[-600:]}")
    elif _cfg(root, "02-knowledge-base")["plugin_settings"]["tools"] != ["search", "getPage"]:
        problems.append(f"M9: a modell listája nem lett az alapérték: {_cfg(root, '02-knowledge-base')['plugin_settings']['tools']}")
    return done(ctx, problems)



def _doctor_secrets(ctx):
    """`./alespec doctor` (E8): egy friss telepítésen `exit 0` (figyelmeztetés lehet); régi
    formátum-jelölőnél és egy platform hiányzó nyilvántartásánál a hibát és a javító parancsot írja,
    `exit 1`. `./alespec secrets`: a nevek, honnan jön az érték, CI-ben kell-e — az érték soha;
    egy üres hely `exit 1`."""
    import json
    from . import layout
    from .matrix import Combo
    from .t0scripts import conventions
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    r = alespec(ctx, root, "doctor")
    expect(r, 0, "Python", "claude: telepítve", "nincs conventions.md", "Ép", problems=problems, label="friss")
    (root / "conventions.md").write_text(conventions().replace("**Konvenciók formátuma:** 10",
                                                               "**Konvenciók formátuma:** 5"), encoding="utf-8")
    r = alespec(ctx, root, "doctor")
    expect(r, 1, "a conventions.md formátuma régi: 5", "/as-project-setup frissítés", problems=problems,
           label="régi jelölő")
    (root / "conventions.md").write_text(conventions(), encoding="utf-8")
    res = layout.install(Combo("copilot", "hu", "hu"), root)
    if res.returncode != 0:
        return Result("fail", f"a copilot telepítése bukott: {(res.stdout + res.stderr)[-300:]}")
    (root / ".github" / "alespec-install.json").unlink()
    r = alespec(ctx, root, "doctor")
    expect(r, 1, "copilot: a keret scriptjei megvannak, de a nyilvántartás (.github/alespec-install.json) hiányzik",
           "./install.sh --platform copilot", problems=problems, label="hiányzó nyilvántartás")
    inst = root / ".alespec-plugins" / "07-jira-x"
    inst.mkdir(parents=True, exist_ok=True)
    (inst / "config.json").write_text(json.dumps({"plugin": "jira", "enabled": True, "plugin_settings": {
        "token_env": "JIRA_X_TOKEN", "email_env": "JIRA_X_EMAIL"}}), encoding="utf-8")
    sec = root / ".alespec-secrets"
    sec.mkdir(exist_ok=True)
    (sec / "local.env").write_text("JIRA_X_TOKEN=titkos-ertek-42\nJIRA_X_EMAIL=\n", encoding="utf-8")
    r = alespec(ctx, root, "secrets")
    expect(r, 1, "JIRA_X_TOKEN", "beállítva: .alespec-secrets/local.env", "JIRA_X_EMAIL",
           "ÜRES: .alespec-secrets/local.env", "CI-ben is kell", "07-jira-x", problems=problems, label="secrets")
    if "titkos-ertek-42" in r.stdout + r.stderr:
        problems.append("a secrets kiírta egy titok értékét")
    (sec / "local.env").write_text("JIRA_X_TOKEN=titkos-ertek-42\nJIRA_X_EMAIL=a@b.c\n", encoding="utf-8")
    r = alespec(ctx, root, "secrets")
    expect(r, 0, "Minden szükséges titok be van állítva", problems=problems, label="secrets, mind kész")
    return done(ctx, problems)


def _test_latest(ctx):
    """`./alespec test unit` (E7): a futás mappája `test-runs/unit/<UTC>/local/` a `results.json`-nel;
    a `test-runs/latest.json` fájl (nem link), a `unit` kulcsa a futásé, a többi kategória kulcsa
    marad; kategória nélkül a használat és a kategóriák, `exit 2`."""
    import json
    import re as _re
    from .t0scripts import DT_HEAD, conventions
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    row = "| unit | gyors | — | `python3 -c pass` | — | — | — | lokális | validate |\n"
    (root / "conventions.md").write_text(
        conventions().replace("**Teszt-kategóriák:** unit\n\n", "**Teszt-kategóriák:** unit\n\n" + DT_HEAD + row
                              + "\n"), encoding="utf-8")
    (root / "test-runs").mkdir()
    old = {"e2e": {"path": "test-runs/e2e/2026-01-01T00-00Z/remote", "env": "remote",
                   "finished_at": "2026-01-01T00-00Z", "verdict": "FAIL", "passed": 1, "failed": 1, "skipped": 0}}
    (root / "test-runs" / "latest.json").write_text(json.dumps(old), encoding="utf-8")
    r = alespec(ctx, root, "test")
    expect(r, 2, "./alespec test <kategória>", "unit", problems=problems, label="kategória nélkül")
    r = alespec(ctx, root, "test", "unit")
    expect(r, 0, "VERDICT: PASS", problems=problems, label="test unit")
    runs = sorted((root / "test-runs" / "unit").glob("*/local/results.json"))
    if len(runs) != 1 or not _re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d-\d\dZ", runs[0].parent.parent.name):
        problems.append(f"a futás mappája nem test-runs/unit/<UTC>/local/: {runs}")
    latest = root / "test-runs" / "latest.json"
    if latest.is_symlink() or not latest.is_file():
        problems.append("a latest.json nem fájl")
    else:
        data = json.loads(latest.read_text(encoding="utf-8"))
        u = data.get("unit") or {}
        if u.get("verdict") != "PASS" or u.get("env") != "local" or not runs \
                or u.get("path") != runs[0].parent.relative_to(root).as_posix():
            problems.append(f"a latest.json unit kulcsa nem a futásé: {u}")
        if data.get("e2e") != old["e2e"]:
            problems.append("a latest.json más kategóriájának kulcsa megváltozott")
    r = alespec(ctx, root, "test", "unit", "staging")
    expect(r, 2, problems=problems, label="ismeretlen környezet")
    return done(ctx, problems)


SETUP_SHEET = {
    "vcs": "git", "main_branch": "ok", "branch_naming": "ok", "provider": "local", "repo_url": "ok",
    "merge_type": "ok", "overview": "Egy kis demó szolgáltatás.", "language": "Python", "runtime": "CPython 3.12",
    "framework": "—", "package_manager": "pip", "build_tool": "—", "containerization": "ok",
    "test_framework": "pytest", "test_categories": "unit", "run_command.unit": "python3 -c pass",
    "run_env.unit": "ok", "run_workdir.unit": "ok", "test_glob.unit": "tests/**/test_*.py", "implement_checks": "none",
    "architecture": "none — egyetlen modul", "ref_lld": "docs/lld.md", "ref_hld": "ok", "ref_api": "ok",
    "ref_api_guideline": "ok", "ref_db": "ok", "ref_external": "ok", "ref_kb": "ok", "ref_confluence": "ok",
    "test_conventions": "not-yet — a csapat később adja meg", "report": "undecided", "pr_submission": "ok",
    "skip_pr_validation": "ok", "deploy_state": "ok", "cycle_dev_test": "ok", "trial_state": "ok", "https": "ok", "local_tls": "ok",
    "issue_target": "undecided", "version": "ok", "version_sync": "ok", "gitignore_test_runs": "ok",
    "deploy_conditions": "ok", "dev_deploy_validate": "ok", "support_code": "ok"}


def _setup_engine(ctx):
    """`./alespec setup-engine` (E9): egy üres projekten a válaszlappal végigvezetve olyan `conventions.md`-t
    renderel, amelyre a `conventions-check.py values` és a `run-tests.py --deploy-state --allow-undecided`
    `exit 0`; a félbehagyott lap után a teljes lap onnan folytat (nem kérdez újra); a `finish` a beállítás
    ágán commitol, és törli az állapotfájlokat; a mag nem lehet `undecided`; a szakasz-mód csak a szakasz
    kérdéseit adja; a `frissítés` a régi formátumot a `conventions-check.py upgrade`-del vezeti át."""
    import json
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    scripts = root / ".claude" / "scripts"
    if not (scripts / "conventions-template.md").is_file():
        problems.append("a telepítő nem írta ki a conventions-template.md-t")
    sheet = ctx.workdir / "sheet.json"
    half = ctx.workdir / "half.json"
    sheet.write_text(json.dumps(SETUP_SHEET, ensure_ascii=False), encoding="utf-8")
    half.write_text(json.dumps(dict(list(SETUP_SHEET.items())[:10]), ensure_ascii=False), encoding="utf-8")
    r = alespec(ctx, root, "setup-engine", "next")
    expect(r, 0, "[vcs]", "Ajánlás: git", problems=problems, label="next")
    # egy kör (élő Copilot-próba: egyesével 32 kérdés): legfeljebb öt kérdés, a későbbiek az ajánlásokból;
    # az állapot nem változik
    r = alespec(ctx, root, "setup-engine", "next", "--json", "--round")
    try:
        views = json.loads(r.stdout)["round"]
        ids = [v["id"] for v in views]
        if len(ids) != 5 or ids[0] != "vcs" or "main_branch" not in ids:
            problems.append(f"a kör nem az első öt kérdés: {ids}")
        # a keret állandó alapértéke nem „a repóból felismerve” (élő próba: a `0.1.0`, a `squash`)
        why = {v["id"]: v["reason"] for v in views}
        if why.get("merge_type") != "a keret alapértéke" or why.get("vcs") != "a repóból felismerve":
            problems.append(f"az ajánlás indoka hibás: {why}")
    except (ValueError, KeyError):
        problems.append(f"a kör kimenete nem JSON: {r.stdout[:160]}")
    state = json.loads((root / ".alespec-requests" / "setup-state.json").read_text(encoding="utf-8"))
    if state["answers"]:
        problems.append(f"a kör megválaszolt kérdést hagyott az állapotban: {list(state['answers'])}")
    r = alespec(ctx, root, "setup-engine", "answer", "architecture", "undecided")
    expect(r, 2, "most kell dönteni", problems=problems, label="a mag nem undecided")
    # a modell javaslat-fájlja (M1–M7): az érvényes bejegyzés ajánlás, a sémán kívüli kimarad
    (root / ".alespec-requests" / "setup-proposals.json").write_text(json.dumps({
        "architecture": {"value": "api: végpontok -> service; service: üzleti logika -> —", "reason": "a kódból"},
        "overview": "nem objektum"}, ensure_ascii=False), encoding="utf-8")
    r = alespec(ctx, root, "setup-engine", "next")
    expect(r, 0, "„overview” bejegyzése nem a séma szerinti", problems=problems, label="javaslat-séma")
    r = alespec(ctx, root, "setup-engine", "answer", "architecture", "ok")
    expect(r, 0, "service", problems=problems, label="javaslat elfogadva")
    alespec(ctx, root, "setup-engine", "reset")
    r = alespec(ctx, root, "setup-engine", "answer", "--answers", str(half))
    expect(r, 1, "nincs válasz a lapon", problems=problems, label="félbehagyott lap")
    state = json.loads((root / ".alespec-requests" / "setup-state.json").read_text(encoding="utf-8"))
    first = dict(state["answers"])
    r = alespec(ctx, root, "setup-engine", "answer", "--answers", str(sheet))
    expect(r, 0, "minden kérdés megválaszolva", problems=problems, label="teljes lap")
    state = json.loads((root / ".alespec-requests" / "setup-state.json").read_text(encoding="utf-8"))
    if any(state["answers"].get(k) != v for k, v in first.items()):
        problems.append("a folytatás felülírta a korábbi válaszokat")
    r = alespec(ctx, root, "setup-engine", "table")
    expect(r, 0, "| T06 |", "NEM ALKALMAZVA", problems=problems, label="table")
    if re.search(r'\{"|\[\]|\[\{', r.stdout or ""):
        problems.append("a tábla nyers JSON-t mutat (élő próba: a riport, a verzió-szinkron, a listák)")
    pending = root / ".alespec-requests" / "conventions-pending.md"
    if "**Dátum:**" not in (pending.read_text(encoding="utf-8") if pending.is_file() else ""):
        problems.append("a conventions-pending.md nem a Dátum-sorral készült")
    r = alespec(ctx, root, "setup-engine", "render")
    expect(r, 0, "conventions.md", problems=problems, label="render")
    conv = (root / "conventions.md").read_text(encoding="utf-8") if (root / "conventions.md").is_file() else ""
    for needle in ("Egy kis demó szolgáltatás.", "**LLD (Low Level Design):** docs/lld.md",
                   "**Deploy állapota:** `not-needed — ", "**Ciklusvégi dev-teszt:** nem", "| unit | gyors | — | `python3 -c pass` |",
                   "nincs előírás — egyetlen modul"):
        if needle not in conv:
            problems.append(f"a renderelt conventions.md-ből hiányzik: {needle}")
    for args, label in ((["conventions-check.py", "values"], "values"),
                        (["run-tests.py", "--deploy-state", "--allow-undecided"], "deploy-state")):
        r = ctx.run(["python3", str(scripts / args[0]), *args[1:]], cwd=root)
        expect(r, 0, problems=problems, label=label)
    r = alespec(ctx, root, "setup-engine", "check")
    expect(r, 0, "A minőségi ellenőrzés zöld", problems=problems, label="check")
    r = alespec(ctx, root, "setup-engine", "finish")
    expect(r, 0, "Commitolva", problems=problems, label="finish")
    if "/as-project-setup deploy" in r.stdout:
        problems.append("a finish nyitott deploy-állapotot jelez, pedig az alap `not-needed` (L37-D23)")
    branch = git(root, "branch", "--show-current").stdout.strip()
    if branch != "feature/project-setup":
        problems.append(f"a finish nem a beállítás ágán commitolt: {branch}")
    left = [n for n in ("setup-state.json", "setup-proposals.json", "conventions-pending.md")
            if (root / ".alespec-requests" / n).exists()]
    if left:
        problems.append(f"a finish után megmaradt: {left}")
    # a szakasz-mód: csak a szakasz kérdései
    r = alespec(ctx, root, "setup-engine", "next", "--section", "deploy", "--json")
    expect(r, 0, problems=problems, label="szakasz")
    try:
        if json.loads(r.stdout)["id"] != "deploy_state":
            problems.append(f"a deploy szakasz első kérdése nem a deploy_state: {r.stdout[:120]}")
    except (ValueError, KeyError):
        problems.append(f"a szakasz-mód kimenete nem JSON: {r.stdout[:120]}")
    for qid, val in (("deploy_state", "not-needed — nincs telepítés"), ("trial_state", "not-needed — nincs"),
                     ("cycle_dev_test", "nem"), ("deploy_conditions", "none"),
                     ("dev_deploy_validate", "no — nincs dev-környezet")):
        alespec(ctx, root, "setup-engine", "answer", qid, val)
    r = alespec(ctx, root, "setup-engine", "next")
    expect(r, 0, "Minden kérdés megválaszolva", problems=problems, label="szakasz vége")
    r = alespec(ctx, root, "setup-engine", "render")
    conv = (root / "conventions.md").read_text(encoding="utf-8")
    if "**Deploy állapota:** `not-needed — nincs telepítés`" not in conv or "Egy kis demó" not in conv:
        problems.append("a szakasz-mód nem a meglévő conventions.md-t írta át")
    # a szakasz-mód is commitol (a `vcs` itt nem kérdés: a tároló dönt), és csak utána törli az állapotot
    r = alespec(ctx, root, "setup-engine", "finish")
    expect(r, 0, "Commitolva", problems=problems, label="szakasz finish")
    if git(root, "log", "-1", "--format=%s").stdout.strip() != "chore: project setup — deploy":
        problems.append("a szakasz-mód finish-e nem commitolt (vagy nem a szakasz üzenetével)")
    # a frissítés: régi formátum-jelölő → upgrade; a `9`-es alak: `undecided` próba-állapot, a dev-teszt mező nélkül
    # (improve-list37 `L37-D28`: a négy soronként átírható sor, a mostani érték az ajánlás)
    if "**Ciklusvégi dev-teszt:** nem" not in conv:
        problems.append("a szakasz-mód nem írta a `Ciklusvégi dev-teszt` mezőt")
    old = re.sub(r"\*\*Ciklusvégi dev-teszt:\*\*[^\n]*\n", "", conv)
    old = re.sub(r"(\*\*Próba-telepítés állapota:\*\*) `[^`]*`", r"\1 `undecided`", old)
    (root / "conventions.md").write_text(old.replace("**Konvenciók formátuma:** 10", "**Konvenciók formátuma:** 9"),
                                         encoding="utf-8")
    git(root, "commit", "-q", "-am", "régi formátum")
    r = alespec(ctx, root, "setup-engine", "next", "--update")
    expect(r, 0, "[deploy_state]", problems=problems, label="update")
    expect(r, 0, "a mostani érték: not-needed — nincs telepítés", problems=problems, label="update ajánlás")
    r = alespec(ctx, root, "setup-engine", "table")
    for want in ("Ciklusvégi dev-teszt: nem", "Próba-telepítés", "HTTPS"):
        if want not in r.stdout:
            problems.append(f"a frissítés táblájából hiányzik: {want!r}")
    for qid in ("deploy_state", "cycle_dev_test", "trial_state", "https"):
        alespec(ctx, root, "setup-engine", "answer", qid, "ok")
    r = alespec(ctx, root, "setup-engine", "answer", "upgrade", "yes")
    r = alespec(ctx, root, "setup-engine", "render")
    expect(r, 0, "upgrade --apply", problems=problems, label="update render")
    upd = (root / "conventions.md").read_text(encoding="utf-8")
    if "**Konvenciók formátuma:** 10" not in upd:
        problems.append("a frissítés nem vitte a jelölőt a mai formátumra")
    for want in ("**Ciklusvégi dev-teszt:** nem", "**Próba-telepítés állapota:** `not-needed — a ciklus nem próbálja ki",
                 "**HTTPS mindenhol:** nem — helyi fejlesztésnél a http elfogadott",
                 "**Deploy állapota:** `not-needed — nincs telepítés`"):
        if upd.count(want) != 1:
            problems.append(f"a frissítés után nem pontosan egyszer áll: {want!r}")
    r = alespec(ctx, root, "setup-engine", "finish")
    expect(r, 0, "Commitolva", problems=problems, label="update finish")
    if git(root, "log", "-1", "--format=%s").stdout.strip() != "chore: project setup — update":
        problems.append("a frissítés finish-e nem commitolt (élő próba: az állapot törlődött, a commit elmaradt)")
    if git(root, "status", "--porcelain", "--", "conventions.md").stdout.strip():
        problems.append("a frissítés után a conventions.md commitolatlan maradt")
    return done(ctx, problems)


def _schema_q(code, qid):
    """A question of a factory plugin's own `setup.json` (its `normalize` / `detect` rule is the plugin's)."""
    import json
    data = json.loads((ROOT / "prompts" / "plugins" / code / "setup.json").read_text(encoding="utf-8"))
    return next(q for q in data["questions"] if q["id"] == qid)


def _plugin_jira_root(ctx):
    """A `jira` címe bármelyik Jira-oldalról (board, backlog) a gyökérre vágódik, és a CLI kiírja, mire —
    élő próba: a felhasználó a backlog címét adta, a plugin ehhez fűzte volna a `/rest/api/…` utat."""
    problems = []
    root, err = _with_codes(ctx, ("jira",))
    if err:
        return Result("fail", err)
    board = "https://x.atlassian.net/jira/software/projects/SCRUM/boards/1/backlog"
    ans = {"identifier": "ATLASSIAN", "role": "follow", "base_url": board, "deployment": "cloud",
           "project_key": "SCRUM"}
    r = alespec(ctx, root, "plugin", "setup", "jira", "--answers", str(_answers_file(ctx, "jr", ans)), "--yes",
                "--no-check")
    expect(r, 0, "https://x.atlassian.net", problems=problems, label="setup jira")
    import json
    for cfg in sorted((root / ".alespec-plugins").glob("*-jira-*/config.json")):
        got = json.loads(cfg.read_text(encoding="utf-8")).get("plugin_settings", {}).get("base_url")
        if got != "https://x.atlassian.net":
            problems.append(f"{cfg.parent.name}: a base_url nem a gyökér: {got!r}")
    import importlib
    import sys
    sys.path.insert(0, str(ROOT / "prompts" / "scripts"))
    cli = importlib.import_module("alespec_plugin_cli")
    for given, want in (("https://jira.corp.example/jira/secure/RapidBoard.jspa?rapidView=1",
                         "https://jira.corp.example/jira"),
                        ("https://jira.corp.example/browse/ABC-12", "https://jira.corp.example"),
                        ("https://x.atlassian.net", "https://x.atlassian.net")):
        got = cli.normalize(_schema_q("jira", "base_url"), given)[0]
        if got != want:
            problems.append(f"jira base_url normalize({given!r}) = {got!r}, nem {want!r}")
    return done(ctx, problems)


def _pty_run(root, args, rules, env=None, limit=90):
    """Egy `./alespec` futás terminálon (pty): minden kérdésre (a kiírás vége `>`, `:`, `]` vagy `)`) az
    első még nem használt, a kérdés előtti szövegben álló minta válasza, különben Enter. → (kód, kiírás)."""
    import pty
    import select
    import signal
    import time
    full = dict(os.environ, **GIT_ENV)
    full["ALESPEC_NO_MODEL"] = "1"
    full["ALESPEC_NO_URL_PROBE"] = "1"
    full.update(env or {})
    full.pop("ALESPEC_PROJECT", None)
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(str(root))
        os.execve(str(Path(root) / "alespec"), ["alespec", *args], full)
    pending, out, used = "", "", []
    deadline = time.time() + limit
    while time.time() < deadline:
        ready, _, _ = select.select([fd], [], [], 0.4)
        if ready:
            try:
                data = os.read(fd, 4096).decode("utf-8", "replace")
            except OSError:
                break
            if not data:
                break
            pending += data
            out += data
            continue
        if pending and pending.rstrip(" ").endswith((">", ":", "]", ")")):
            answer = ""
            for k, v in rules.items():
                if k in pending and k not in used:
                    answer = v
                    used.append(k)
                    break
            os.write(fd, (answer + "\r").encode())
            pending = ""
    else:
        os.kill(pid, signal.SIGKILL)
        out += "\n== TIMEOUT"
    _, status = os.waitpid(pid, 0)
    return os.waitstatus_to_exitcode(status), out


def _plugin_url_normalize(ctx):
    """improve-list36 — egy szolgáltatás bármelyik oldalának címe jó: a `testmo` címéből a gyökér és a
    projekt azonosítója (`site-root`), a `sonar-remote` hosztjába beillesztett címből a host, a séma, a
    port, az út-előtag és a projekt kulcsa (`url-host`) — egy válaszfájlban adott kulcs (itt a sémáé)
    erősebb a címnél, ha a kérdés később jön; a `jira` címéből a projekt kulcsa is; a Confluence-oldal
    címe a szerkesztő útja és a paraméterek nélkül, a rövid link hibás válasz (`confluence-page`)."""
    problems = []
    root, err = _with_codes(ctx, ("testmo", "sonar-remote", "jira", "confluence-docbridge"))
    if err:
        return Result("fail", err)
    # a `require`-nek nem megfelelő cím hibája a plugin saját nyelvi szövege (`invalid_url`), nem a kereté
    ans = {"use": "design-input", "identifier": "CONF", "conventions:lld": "https://x.atlassian.net/wiki/x/AbCd"}
    r = alespec(ctx, root, "plugin", "setup", "confluence-docbridge", "--answers", str(_answers_file(ctx, "cf", ans)),
                "--yes", "--no-check")
    expect(r, 2, "/wiki/spaces/<KULCS>/pages/<szám>/", problems=problems, label="confluence rövid link")
    ans = {"identifier": "QA", "use": "both", "instance": "https://acme.testmo.net/projects/view/7"}
    r = alespec(ctx, root, "plugin", "setup", "testmo", "--answers", str(_answers_file(ctx, "tm", ans)), "--yes",
                "--no-check")
    expect(r, 0, "https://acme.testmo.net", "project_id=7", problems=problems, label="setup testmo")
    for cfg in sorted((root / ".alespec-plugins").glob("*-testmo-*/config.json")):
        import json
        s = json.loads(cfg.read_text(encoding="utf-8")).get("plugin_settings", {})
        if (s.get("instance"), str(s.get("project_id"))) != ("https://acme.testmo.net", "7"):
            problems.append(f"{cfg.parent.name}: {s.get('instance')!r}, {s.get('project_id')!r}")
    ans = {"identifier": "SQ", "host": "http://sonar.corp.example:9000/sonar/dashboard?id=shop-api"}
    r = alespec(ctx, root, "plugin", "setup", "sonar-remote", "--answers", str(_answers_file(ctx, "sq", ans)),
                "--yes", "--no-check")
    expect(r, 0, "sonar.corp.example", "port=9000", "path_prefix=/sonar", problems=problems, label="setup sonar")
    name = next((p.name for p in sorted((root / ".alespec-plugins").glob("*-sonar-remote"))), None)
    s = _cfg(root, name).get("plugin_settings", {}) if name else {}
    want = {"scheme": "http", "host": "sonar.corp.example", "port": "9000", "path_prefix": "/sonar",
            "project_key": "shop-api"}
    got = {k: s.get(k) for k in want}
    if got != want:
        problems.append(f"sonar-remote: {got} (várt {want})")
    import importlib
    import importlib.util
    import json
    import sys
    sys.path.insert(0, str(ROOT / "prompts" / "scripts"))
    cli = importlib.import_module("alespec_plugin_cli")
    q = _schema_q("jira", "base_url")
    if cli.normalize(q, "https://x.atlassian.net/browse/SHOP-12") != ("https://x.atlassian.net", {"project_key": "SHOP"}):
        problems.append(f"jira: {cli.normalize(q, 'https://x.atlassian.net/browse/SHOP-12')}")
    q = _schema_q("confluence-docbridge", "conventions:lld")
    got = cli.parse_value(q, "https://x.atlassian.net/wiki/spaces/D/pages/edit-v2/12?draftShareId=1, "
                             "https://x.atlassian.net/wiki/spaces/D/pages/34/LLD?atlOrigin=a")
    if got != ["https://x.atlassian.net/wiki/spaces/D/pages/12", "https://x.atlassian.net/wiki/spaces/D/pages/34/LLD"]:
        problems.append(f"confluence-page: {got}")
    # több cím: egy sorban szóközzel vagy sortöréssel is; terminálon az első után soronként még egy (üres: kész)
    got = cli.parse_value(q, "https://x.atlassian.net/wiki/spaces/D/pages/1/A https://x.atlassian.net/wiki/spaces/D/pages/2/B\n"
                             "https://x.atlassian.net/wiki/spaces/D/pages/3/C")
    if len(got) != 3:
        problems.append(f"a szóközzel / sortöréssel elválasztott címek: {got}")
    # terminálon a címlista (`"type": "list", "item": "url"` — bármelyik plugin sémájában): soronként egy,
    # sorszámmal; minden cím rögtön kipróbálva; üres sor: kész; az első sorban az üres a mostanit hagyja
    import builtins
    os.environ["ALESPEC_NO_URL_PROBE"] = "1"
    feed = iter(["https://x.atlassian.net/wiki/spaces/D/pages/1/A", "nem-cím",
                 "https://x.atlassian.net/wiki/spaces/D/pages/7/B?atlOrigin=x https://x.atlassian.net/wiki/spaces/D/pages/1/A",
                 "https://x.atlassian.net/wiki/spaces/D/pages/8/C", "", ""])
    real_input = builtins.input
    builtins.input = lambda prompt="": next(feed)
    try:
        asker = object.__new__(cli.Asker)
        got = asker._ask_url_list(q, [])
        kept = asker._ask_url_list(q, ["https://x.atlassian.net/wiki/spaces/D/pages/9/OLD"])
    finally:
        builtins.input = real_input
        os.environ.pop("ALESPEC_NO_URL_PROBE", None)
    if got != ["https://x.atlassian.net/wiki/spaces/D/pages/1/A", "https://x.atlassian.net/wiki/spaces/D/pages/7/B",
               "https://x.atlassian.net/wiki/spaces/D/pages/8/C"]:
        problems.append(f"a soronkénti címlista: {got}")
    if kept != ["https://x.atlassian.net/wiki/spaces/D/pages/9/OLD"]:
        problems.append(f"az első üres sor nem a mostani listát hagyta: {kept}")
    # a cím kipróbálása (`probe_url`): 200 → ok, 401 → warn (bejelentkezés kellhet), zárt port → down
    import http.server
    import socket
    import threading

    class H(http.server.BaseHTTPRequestHandler):
        def do_HEAD(self):
            self.send_response(401 if self.path.startswith("/login") else 200)
            self.end_headers()

        def log_message(self, *a):
            pass
    srv = http.server.HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        closed = sock.getsockname()[1]
    try:
        states = [(cli.probe_url(u, timeout=3) or ("off",))[0]
                  for u in (base + "/page", base + "/login", f"http://127.0.0.1:{closed}/x")]
    finally:
        srv.shutdown()
    if states != ["ok", "warn", "down"]:
        problems.append(f"probe_url: {states} (várt ok, warn, down)")
    try:
        cli.parse_value(dict(q, type="url"), "https://x.atlassian.net/wiki/x/AbCd")
        problems.append("confluence-page: a rövid linket elfogadta")
    except ValueError:
        pass
    q = _schema_q("sonar-remote", "host")
    if cli.normalize(q, "sonarcloud.io") != ("sonarcloud.io", {}):
        problems.append("url-host: a puszta hosztot is átírta")
    # egy régebbi példányban oldal-cím áll (a levágás előttről): az új példány ajánlása mégis a gyökér
    cfg = next(iter(sorted((root / ".alespec-plugins").glob("*-testmo-*/config.json"))), None)
    if cfg:
        data = json.loads(cfg.read_text(encoding="utf-8"))
        data["plugin_settings"]["instance"] = "https://acme.testmo.net/projects/view/7"
        cfg.write_text(json.dumps(data, indent=2), encoding="utf-8")
        r = alespec(ctx, root, "plugin", "schema", "testmo", "--json")
        try:
            rec = {x["id"]: x.get("recommendation") for x in json.loads(r.stdout)["questions"]}.get("instance")
        except (ValueError, KeyError):
            rec = r.stdout[-300:]
        if rec != "https://acme.testmo.net":
            problems.append(f"a meglévő példány oldal-címét ajánlotta, nem a gyökeret: {rec!r}")
    # a jira plugin a HTML-választ (az oldal-címre állított base_url-t) a gyökér megnevezésével jelzi
    spec = importlib.util.spec_from_file_location("jira_run_t0", ROOT / "prompts" / "plugins" / "jira" / "run.py")
    try:
        jr = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(jr)
        j = object.__new__(jr.Jira)
        j.base = "https://x.atlassian.net/jira/software/projects/SCRUM/boards/1/backlog"
        if "set it to https://x.atlassian.net" not in j._page_hint():
            problems.append(f"jira: az oldal-cím jelzése hiányzik: {j._page_hint()!r}")
        j.base = "https://x.atlassian.net"
        if j._page_hint():
            problems.append("jira: a gyökérre is oldal-címet jelzett")
    except Exception as e:   # noqa: BLE001 — a teszt hibája a jegyzőkönyvbe
        problems.append(f"jira run.py betöltése: {e}")
    return done(ctx, problems)


def _plugin_secret_prompt(ctx):
    """improve-list36 — terminálon a `setup` végén a még üres titkot bekéri: a beírt érték
    a `.alespec-secrets/local.env`-be kerül (a fájl csak a tulajdonosé), a kiírásban nem jelenik meg; Enter
    kihagyja; egy már beállított titkot nem kér újra, csak rákérdez, azt használja-e (Enter: marad, `n`: az új
    váltja); a meglévő példány értéke az ajánlás; nem interaktívan (`--answers`) nem kérdez; a `secrets set`
    után az érintett példányok `check`-je fut, terminál nélkül `exit 2`."""
    problems = []
    root, err = _with_codes(ctx, ("webhook",))
    if err:
        return Result("fail", err)
    secret = "https://hooks.example/T0-very-secret-value"
    code, out = _pty_run(root, ["plugin", "setup", "webhook", "--no-check"],
                         {"Hová kötöd": "after_merge", "<AZONOSÍTÓ>": "TEAM_SLACK",
                          "TEAM_SLACK_WEBHOOK_URL": secret})
    if code != 0:
        problems.append(f"setup webhook (pty): exit {code}: {out[-600:]}")
    for needle in ("🔑", "TEAM_SLACK_WEBHOOK_URL", "✓ TEAM_SLACK_WEBHOOK_URL"):
        if needle not in out:
            problems.append(f"a kiírásból hiányzik: {needle!r}")
    if out.count(secret) > 1:          # a bevitel látható (a felhasználó kérése): csak a beírás visszhangja
        problems.append("a titok értékét a parancs is kiírta")
    env = root / ".alespec-secrets" / "local.env"
    text = env.read_text(encoding="utf-8") if env.is_file() else ""
    if f"TEAM_SLACK_WEBHOOK_URL={secret}" not in text.splitlines():
        problems.append("a titok nem került a local.env-be")
    if env.is_file() and env.stat().st_mode & 0o077:
        problems.append(f"a local.env mások számára is olvasható: {oct(env.stat().st_mode)}")
    # a már beállított titkot nem kéri újra: rákérdez, azt használja-e (Enter: marad); a meglévő példány
    # értéke (a formátum) az ajánlás, a példány nevével
    code, out = _pty_run(root, ["plugin", "setup", "webhook", "--name", "chat2", "--no-check"],
                         {"Hová kötöd": "after_merge", "<AZONOSÍTÓ>": "TEAM_SLACK"})
    if "már be van állítva" not in out or "marad a meglévő" not in out:
        problems.append(f"a beállított titokra nem kérdezett rá: {out[-500:]}")
    if "a meglévő 01-webhook példány értéke" not in out:
        problems.append(f"a meglévő példány értékét nem ajánlotta: {out[-800:]}")
    if f"TEAM_SLACK_WEBHOOK_URL={secret}" not in env.read_text(encoding="utf-8").splitlines():
        problems.append("a megtartott titok megváltozott")
    # név nélküli `setup`, ha a kódból már van példány: előbb rákérdez — `3` kilép, semmi sem változik;
    # `1` → a meglévő módosítása (`update`) a választott példányon
    before = sorted(x.name for x in (root / ".alespec-plugins").iterdir())
    code, out = _pty_run(root, ["plugin", "setup", "webhook", "--no-check"], {"Újat adsz hozzá": "3"})
    if code != 0 or "01-webhook" not in out or "semmi sem változott" not in out \
            or sorted(x.name for x in (root / ".alespec-plugins").iterdir()) != before:
        problems.append(f"setup a meglévő mellett (kilépés): exit {code}: {out[-500:]}")
    code, out = _pty_run(root, ["plugin", "setup", "webhook", "--no-check"],
                         {"Újat adsz hozzá": "1", "Melyiket módosítod": "2"})
    if code != 0 or "plugin update 02-chat2" not in out \
            or sorted(x.name for x in (root / ".alespec-plugins").iterdir()) != before:
        problems.append(f"setup a meglévő mellett (módosítás): exit {code}: {out[-700:]}")
    code, out = _pty_run(root, ["plugin", "setup", "webhook", "--name", "chat3", "--no-check"],
                         {"Hová kötöd": "after_merge", "<AZONOSÍTÓ>": "OPS_CHAT"})
    if "OPS_CHAT_WEBHOOK_URL: " not in out or "kihagyva" not in out:
        problems.append(f"az Enter nem hagyta ki a titkot: {out[-400:]}")
    if "OPS_CHAT_WEBHOOK_URL=" in (env.read_text(encoding="utf-8") if env.is_file() else ""):
        problems.append("a kihagyott titok sora mégis bekerült")
    # `secrets set`: az üreset kéri; a beállítottra rákérdez — `n` → az újat kéri, és lecseréli; utána a check
    secret2 = "https://hooks.example/T0-rotated"
    code, out = _pty_run(root, ["secrets", "set"], {"ezt használod?": "n", "TEAM_SLACK_WEBHOOK_URL": secret2,
                                                    "OPS_CHAT_WEBHOOK_URL": "https://hooks.example/ops"})
    if "✓ OPS_CHAT_WEBHOOK_URL" not in out or "✓ TEAM_SLACK_WEBHOOK_URL" not in out or "-chat3" not in out:
        problems.append(f"secrets set: {out[-600:]}")
    if out.count("https://hooks.example/ops") > 1 or out.count(secret2) > 1:
        problems.append("secrets set: a titok értéke megjelent a kiírásban")
    lines = env.read_text(encoding="utf-8").splitlines()
    if f"TEAM_SLACK_WEBHOOK_URL={secret2}" not in lines or sum(x.startswith("TEAM_SLACK_WEBHOOK_URL=") for x in lines) != 1:
        problems.append("a lecserélt titok nem egy sorban, az új értékkel áll")
    r = alespec(ctx, root, "secrets", "set")
    expect(r, 2, problems=problems, label="secrets set terminál nélkül")
    r = alespec(ctx, root, "plugin", "setup", "webhook", "--name", "chat4", "--answers",
                str(_answers_file(ctx, "wh", {"identifier": "CI_CHAT", "@run": "after_merge"})), "--yes", "--no-check")
    expect(r, 0, problems=problems, label="nem interaktív")
    if "🔑" in r.stdout:
        problems.append("nem interaktívan is kérte a titkot")
    return done(ctx, problems)


def _pty_keys(root, keys, limit=60):
    """`./alespec` paraméter nélkül, terminálon (pty): a billentyűk sorban (up, down, left, enter, esc, q
    vagy szöveg), 0.4 s szünettel. → (kód, a kiírás az ANSI-vezérlők nélkül)."""
    import pty
    import select
    import signal
    import time
    codes = {"up": "\x1b[A", "down": "\x1b[B", "right": "\x1b[C", "left": "\x1b[D", "enter": "\r", "esc": "\x1b"}
    full = dict(os.environ, **GIT_ENV)
    full["ALESPEC_NO_MODEL"] = "1"
    full["ALESPEC_NO_URL_PROBE"] = "1"
    for k in ("CI", "AS_CI_RUN", "ALESPEC_NO_MENU", "ALESPEC_PROJECT"):
        full.pop(k, None)
    full.update({"COLUMNS": "100", "LINES": "40"})
    pid, fd = pty.fork()
    if pid == 0:
        os.chdir(str(root))
        os.execve(str(Path(root) / "alespec"), ["alespec"], full)
    out = []

    def drain(t):
        end = time.time() + t
        while time.time() < end:
            if select.select([fd], [], [], 0.05)[0]:
                try:
                    out.append(os.read(fd, 65536).decode("utf-8", "replace"))
                except OSError:
                    return
    drain(1.5)
    for k in keys:
        os.write(fd, codes.get(k, k).encode())
        drain(0.4)
    deadline = time.time() + limit
    code = None
    while time.time() < deadline:
        drain(0.3)
        done_pid, status = os.waitpid(pid, os.WNOHANG)
        if done_pid:
            code = os.waitstatus_to_exitcode(status)
            break
    if code is None:
        os.kill(pid, signal.SIGKILL)
        os.waitpid(pid, 0)
    return code, re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", "".join(out))


def _menu(ctx):
    """improve-list36 — `./alespec` paraméter nélkül, terminálban: angol menü nyilakkal (a parancsok rövid
    leírással, a súgósor), a `plugin` alparancsai, a telepített kódok, a példányok; ←/Esc vissza, q kilép
    (`exit 0`); Enter a kiválasztottat futtatja, előtte kiírja a teljes parancsot; terminál nélkül a súgó."""
    problems = []
    root, err = _with_codes(ctx, ("testmo",))
    if err:
        return Result("fail", err)
    code, out = _pty_keys(root, ["q"])
    for needle in ("plugin", "manage plugins", "secrets", "↑/↓ move", "←/Esc: back", "q: quit"):
        if needle not in out:
            problems.append(f"a menüből hiányzik: {needle!r}")
    if code != 0:
        problems.append(f"q: exit {code}")
    code, out = _pty_keys(root, ["enter", "down", "enter", "esc", "esc", "q"])
    for needle in ("plugin › setup", "testmo", "Testmo: cases and results", "new instance"):
        if needle not in out:
            problems.append(f"plugin › setup: hiányzik {needle!r}")
    if code != 0:
        problems.append(f"vissza, majd q: exit {code}")
    idx = [n for n in ("plugin", "secrets", "doctor", "status", "gate", "test", "agent", "version")]
    code, out = _pty_keys(root, ["down"] * idx.index("version") + ["enter", "enter", "q"])
    if "→ ./alespec version" not in out or "ale-spec v" not in out:
        problems.append(f"version a menüből: {out[-400:]}")
    # a parancs után: Enter vissza a menübe (a főmenü, a `version` során), q kilép
    after = out.split("back to the menu", 1)[-1] if "back to the menu" in out else ""
    if not after or "installed version" not in after or code != 0:
        problems.append(f"a parancs után nem tért vissza a menübe (exit {code}): {out[-500:]}")
    # egy csoport (a testmo `both` ága: két példány) a példánylistán egy sor, a darabszámmal; kiválasztva a
    # második szint: „all 2 together” (→ `--group`), alatta a tagok
    ans = {"identifier": "QA", "use": "both", "instance": "https://acme.testmo.net", "project_id": "7"}
    r = alespec(ctx, root, "plugin", "setup", "testmo", "--answers", str(_answers_file(ctx, "menu-grp", ans)), "--yes",
                "--no-check")
    expect(r, 0, problems=problems, label="setup testmo both")
    code, out = _pty_keys(root, ["enter", "down", "down", "enter", "enter", "esc", "esc", "esc", "q"])
    for needle in ("testmo-1", "group of 2", "all 2 together"):
        if needle not in out:
            problems.append(f"plugin › update: a csoport sorából hiányzik {needle!r}: {out[-600:]}")
    code, out = _pty_keys(root, ["enter"] + ["down"] * 4 + ["enter", "enter", "enter", "enter", "q"])
    if "--group" not in out or out.count("enabled") + out.count("bekapcsolva") < 2:
        problems.append(f"plugin › enable › a csoport egyben: {out[-600:]}")
    # vissza oda, ahonnan indult: a `plugin` szintje (a menü útja és az alparancsok)
    after = out.split("back to the menu", 1)[-1] if "back to the menu" in out else ""
    if "./alespec › plugin" not in after or "settings of an instance" not in after or code != 0:
        problems.append(f"a plugin-művelet után nem a plugin szintjére tért vissza (exit {code}): {out[-500:]}")
    r = alespec(ctx, root)
    if "Commands" not in r.stdout and "Parancsok" not in r.stdout:
        problems.append("terminál nélkül nem a súgó jött")
    return done(ctx, problems)


def _setup_engine_training(ctx):
    """improve-list36 — gyakorló telepítésben a beállítás csak a legszükségesebbet kérdezi: a motor minden
    ajánlását maga fogadja el (`auto: training`), és csak a `TRAINING_ASK` kérdéseit (`"ask": true`) és az
    ajánlás nélkülieket (`"invent": true` — a modell találja ki) adja; az LLD-t (`ref_lld`) is a modellnek;
    a rendes telepítésben és a szakasz-módban minden a régi úton megy."""
    import json
    problems = []
    root, err = install(ctx, "hu")
    if err:
        return Result("fail", err)
    env = {"ALESPEC_SETUP_TRAINING": "1"}
    seen, asked, invented = [], [], []
    for _ in range(40):
        r = alespec(ctx, root, "setup-engine", "next", "--json", env=env)
        try:
            view = json.loads(r.stdout)
        except ValueError:
            problems.append(f"next --json: {r.stdout[-300:]} {r.stderr[-300:]}")
            break
        if view.get("done"):
            break
        seen.append(view["id"])
        if not view.get("training"):
            problems.append(f"{view['id']}: a nézetből hiányzik a training jelzés")
        (asked if view.get("ask") else invented).append(view["id"])
        value = {"overview": "Egy webshop kosár-szolgáltatása.", "language": "Java 21",
                 "framework": "Spring Boot"}.get(view["id"]) or view.get("recommendation") or {
            "ref_lld": "docs/lld.md", "architecture": "none — gyakorló projekt",
            "test_conventions": "not-yet — gyakorló projekt", "implement_checks": "none",
            "issue_project_code": "SHOP", "issue_customer_terms": "none"}.get(view["id"], "—")
        if view["id"] == "ref_lld":
            (root / "docs").mkdir(exist_ok=True)
            (root / "docs" / "lld.md").write_text("# LLD\n", encoding="utf-8")
        r = alespec(ctx, root, "setup-engine", "answer", view["id"], str(value), env=env)
        if r.returncode != 0:
            problems.append(f"answer {view['id']}={value!r}: {r.stdout[-200:]} {r.stderr[-200:]}")
            break
    if asked[:3] != ["overview", "language", "framework"]:
        problems.append(f"a kérdezett kérdések: {asked} (várt: overview, language, framework)")
    if "ref_lld" not in invented:
        problems.append(f"az LLD nem a modellé (invent): {invented}")
    if len(seen) > 12:
        problems.append(f"túl sok kérdés jött gyakorló módban ({len(seen)}): {seen}")
    for q in ("vcs", "main_branch", "merge_type", "version"):
        if q in seen:
            problems.append(f"gyakorló módban is megkérdezte: {q}")
    state = json.loads((root / ".alespec-requests" / "setup-state.json").read_text(encoding="utf-8"))
    if (state.get("auto") or {}).get("vcs") != "training":
        problems.append(f"a motor nem jelölte a maga döntését: {state.get('auto')}")
    # rendes telepítésben az első kérdés a vcs, ask/invent nélkül
    root2, err = install(ctx, "hu", sub="normal")
    if err:
        return Result("fail", err)
    r = alespec(ctx, root2, "setup-engine", "next", "--json")
    try:
        view = json.loads(r.stdout)
        if view["id"] != "vcs" or "training" in view:
            problems.append(f"rendes telepítés: {view['id']}, {sorted(view)}")
    except (ValueError, KeyError):
        problems.append(f"rendes next --json: {r.stdout[-200:]}")
    return done(ctx, problems)


def _plugin_groups(ctx):
    """improve-list36 — egy beállítás több példánya csoport (`.alespec-plugins/groups.json`): a setup elején
    figyelmeztet, hogy a választástól függően több példány jön létre (melyik hány, melyik pontokra); a setup
    beírja a csoportot, a `list` mutatja; az `update --group` a közös kérdést egyszer, mindhárom példányba
    írja, a példányonkéntit csak oda, ahol érvényes; terminálon a csoporttag update-je rákérdez, a meglévő
    melletti setup a csoportot kínálja elsőnek; a `rename` átírja, a `delete` kiveszi a nevet (egy tagnál a
    csoport, üresen a fájl megszűnik); terminálon egy csoporttag törlése rákérdez (csak ez / az egész csoport /
    semmi), a `delete --group` az egész csoportot törli; a doctor a nem létező tagot jelzi."""
    import json
    problems = []
    root, err = _with_codes(ctx, ("jira",))
    if err:
        return Result("fail", err)
    gfile = root / ".alespec-plugins" / "groups.json"
    ans = {"role": "follow", "base_url": "https://acme.atlassian.net", "deployment": "cloud",
           "identifier": "ACME", "project_key": "ZZ"}
    r = alespec(ctx, root, "plugin", "setup", "jira", "--answers", str(_answers_file(ctx, "grp", ans)), "--yes",
                "--no-check")
    expect(r, 0, "több példányt is létrehozhat", "follow", "3 példány", "1 példány", "jira-done (after_merge)",
           "a(z) jira-1 csoport", problems=problems, label="setup jira follow")
    names = sorted(f.name for f in (root / ".alespec-plugins").glob("*-jira-*"))
    groups = json.loads(gfile.read_text(encoding="utf-8")).get("groups") if gfile.is_file() else None
    if groups != [{"id": "jira-1", "code": "jira", "choice": "follow", "instances": names}]:
        return Result("fail", f"groups.json: {groups!r} (példányok: {names})")
    r = alespec(ctx, root, "plugin", "list")
    expect(r, 0, "CSOPORTOK", "jira-1 (jira, follow): " + ", ".join(names), problems=problems, label="list")
    read, move, done_ = names
    r = alespec(ctx, root, "plugin", "update", move, "--group", "--set", "base_url=https://other.atlassian.net",
                "--set", "project_key=QQ", "--no-check")
    expect(r, 0, problems=problems, label="update --group --set")
    for n in names:
        st = _cfg(root, n).get("plugin_settings", {})
        if st.get("base_url") != "https://other.atlassian.net":
            problems.append(f"{n}: a csoport közös címe nem változott: {st.get('base_url')!r}")
    if _cfg(root, move)["plugin_settings"].get("project_key") != "QQ":
        problems.append("a jira-move projektkulcsa nem változott")
    if _cfg(root, read)["plugin_settings"].get("project_key") not in (None, "", "ZZ"):
        problems.append("a jira-read a nem rá érvényes kérdés értékét kapta")
    code, out = _pty_run(root, ["plugin", "update", read, "--no-check"], {"csoport tagja": ""})
    if code != 0 or ", ".join(names) not in out:
        problems.append(f"a csoporttag update-je nem az egész csoportot vette: exit {code}: {out[-600:]}")
    code, out = _pty_run(root, ["plugin", "setup", "jira", "--no-check"],
                         {"Újat adsz hozzá": "1", "Melyiket módosítod": "1"})
    if code != 0 or "--group" not in out or "jira-1" not in out:
        problems.append(f"a meglévő melletti setup nem a csoportot kínálta: exit {code}: {out[-600:]}")
    if sorted(f.name for f in (root / ".alespec-plugins").glob("*-jira-*")) != names:
        problems.append("a csoport módosítása új példányt hozott létre")
    new_done = done_.split("-", 1)[0] + "-jira-close"
    r = alespec(ctx, root, "plugin", "rename", done_, "jira-close")
    expect(r, 0, problems=problems, label="rename")
    g = json.loads(gfile.read_text(encoding="utf-8"))["groups"][0]["instances"]
    if g != [read, move, new_done]:
        problems.append(f"a rename nem írta át a csoportot: {g}")
    # a doctor a nem létező tagot jelzi
    bad = {"groups": [{"id": "jira-1", "code": "jira", "choice": "follow", "instances": [read, move, new_done,
                                                                                       "77-ghost"]}]}
    saved = gfile.read_text(encoding="utf-8")
    gfile.write_text(json.dumps(bad), encoding="utf-8")
    r = alespec(ctx, root, "doctor")
    if "77-ghost" not in r.stdout + r.stderr:
        problems.append(f"a doctor nem jelezte a nem létező csoporttagot: {(r.stdout + r.stderr)[-500:]}")
    gfile.write_text(saved, encoding="utf-8")
    # terminálon egy csoporttag törlése rákérdez: csak ez / az egész csoport / semmi — itt: semmi
    code, out = _pty_run(root, ["plugin", "delete", read], {"Mit törölsz": "3"})
    if "egész csoportot" not in out or not (root / ".alespec-plugins" / read).is_dir():
        problems.append(f"a csoporttag törlése nem kérdezett, vagy mégis törölt: {out[-500:]}")
    r = alespec(ctx, root, "plugin", "delete", read, "--yes")
    expect(r, 0, "csoportban maradt", problems=problems, label="delete 1")
    r = alespec(ctx, root, "plugin", "delete", move, "--yes")
    expect(r, 0, "megszűnt", problems=problems, label="delete 2")
    if gfile.exists():
        problems.append("az egy tagúra fogyott csoport után a groups.json megmaradt")
    alespec(ctx, root, "plugin", "delete", new_done, "--yes")
    # az egész csoport egyben: `--group --yes`, és terminálon a 2-es választás
    for how in ("flag", "pty"):
        r = alespec(ctx, root, "plugin", "setup", "jira", "--answers", str(_answers_file(ctx, "grp2", ans)), "--yes",
                    "--no-check")
        fresh = sorted(f.name for f in (root / ".alespec-plugins").glob("*-jira-*"))
        if len(fresh) != 3 or not gfile.is_file():
            problems.append(f"{how}: az újabb setup: {fresh}")
            break
        if how == "flag":
            r = alespec(ctx, root, "plugin", "delete", fresh[1], "--group", "--yes")
            expect(r, 0, "megszűnt", problems=problems, label="delete --group")
        else:
            code, out = _pty_run(root, ["plugin", "delete", fresh[0]], {"Mit törölsz": "2", "Törlöd": "i"})
        left = sorted(f.name for f in (root / ".alespec-plugins").glob("*-jira-*"))
        if left or gfile.exists():
            problems.append(f"{how}: az egész csoport törlése után maradt: {left}, groups.json: {gfile.exists()}")
    return done(ctx, problems)


def _plugin_reuse_previous(ctx):
    """improve-list36 — új példány egy már beállított kód mellé: a kérdések ajánlása a korábbi példányok
    értéke, előbb az azonos szerepűé (a sorszám nélkül azonos név, pl. `jira-move`) — a cím, a projekt
    kulcsa, a státuszok, és a `sets`-es kérdés (hol fut) is; Enterrel elfogadva az új példány ugyanazt kapja."""
    import json
    problems = []
    root, err = _with_codes(ctx, ("jira",))
    if err:
        return Result("fail", err)
    ans = {"role": "follow", "base_url": "https://acme.atlassian.net", "deployment": "cloud",
           "identifier": "ACME", "project_key": "ZZ", "transition_map.after_cycle_open": "Custom Spec"}
    r = alespec(ctx, root, "plugin", "setup", "jira", "--answers", str(_answers_file(ctx, "reuse", ans)), "--yes",
                "--no-check")
    expect(r, 0, problems=problems, label="az első jira-beállítás")
    old = {re.sub(r"^\d+-", "", f.name): f.name for f in (root / ".alespec-plugins").glob("*-jira-*")}
    if set(old) != {"jira-read", "jira-move", "jira-done"}:
        return Result("fail", f"a példányok: {sorted(old.values())}")
    r = alespec(ctx, root, "plugin", "update", old["jira-move"], "--set", "where=local", "--no-check")
    expect(r, 0, problems=problems, label="update where=local")
    code, out = _pty_run(root, ["plugin", "setup", "jira", "--no-check"], {"Újat adsz hozzá": "2"})
    if code != 0:
        problems.append(f"a második setup: exit {code}: {out[-800:]}")
    new = {re.sub(r"^\d+-", "", f.name): f.name for f in (root / ".alespec-plugins").glob("*-jira-*")
           if f.name not in old.values()}
    if set(new) != {"jira-read", "jira-move", "jira-done"}:
        return Result("fail", f"az új példányok: {sorted(new.values())}: {out[-800:]}")
    for role in new:
        a = _cfg(root, old[role]).get("plugin_settings", {})
        b = _cfg(root, new[role]).get("plugin_settings", {})
        for key in ("base_url", "user_env", "token_env", "project_key", "transition_map", "skip_in_ci",
                    "only_in_ci"):
            if a.get(key) != b.get(key):
                problems.append(f"{new[role]}.{key}: {b.get(key)!r} (a régi {old[role]}: {a.get(key)!r})")
    if not _cfg(root, new["jira-move"]).get("plugin_settings", {}).get("skip_in_ci"):
        problems.append("az új jira-move nem örökölte a régi jira-move `where=local`-ját")
    if _cfg(root, new["jira-read"]).get("plugin_settings", {}).get("skip_in_ci"):
        problems.append("az új jira-read a jira-move `where=local`-ját kapta, nem az azonos szerepűét")
    if "a meglévő" not in out:
        problems.append(f"a kérdésnél nem írta ki, melyik példány értéke: {out[-600:]}")
    return done(ctx, problems)


def _plugin_schema(ctx):
    """improve-list36 — `./alespec plugin schema <kód> --json`: a beállítás kérdései az ágensnek (a
    szétágazás, a titok-azonosító ajánlása, a kérdések szövege a projekt nyelvén, az ajánlás); a válaszaiból a
    `plugin setup <kód> --answers … --yes` nem interaktívan példányt ír; nem telepített kód → `exit 2`."""
    import json
    problems = []
    root, err = _with_codes(ctx, ("testmo",))
    if err:
        return Result("fail", err)
    r = alespec(ctx, root, "plugin", "schema", "testmo", "--json")
    try:
        data = json.loads(r.stdout)
    except ValueError:
        return done(ctx, [f"schema --json: {r.stdout[-300:]} {r.stderr[-300:]}"])
    ids = [q["id"] for q in data.get("questions", [])]
    if data.get("fanout", {}).get("id") != "use" or "instance" not in ids or not data.get("identifier"):
        problems.append(f"a séma: fanout {data.get('fanout', {}).get('id')}, {ids[:5]}, {data.get('identifier')}")
    tok = next((q for q in data["questions"] if q["id"] == "token_env"), {})
    if not str(tok.get("recommendation", "")).endswith("_TOKEN") or "secrets set" not in tok.get("note", ""):
        problems.append(f"token_env: {tok}")
    inst = next((q for q in data["questions"] if q["id"] == "instance"), {})
    if not inst.get("label") or (inst.get("normalize") or {}).get("keep") != "origin" \
            or "_invalid" in (inst.get("normalize") or {}):
        problems.append(f"instance: {inst}")
    answers = {"use": "results", "identifier": "QA", "instance": "https://acme.testmo.net/projects/view/3"}
    r = alespec(ctx, root, "plugin", "setup", "testmo", "--answers", str(_answers_file(ctx, "sch", answers)),
                "--yes", "--no-check")
    expect(r, 0, problems=problems, label="setup a séma válaszaival")
    # a meglévő példány értéke a következő beállítás ajánlása (a példány nevével)
    r = alespec(ctx, root, "plugin", "schema", "testmo", "--json")
    inst = next((q for q in json.loads(r.stdout)["questions"] if q["id"] == "instance"), {})
    if inst.get("recommendation") != "https://acme.testmo.net" or not inst.get("from_instance"):
        problems.append(f"a meglévő példány címe nem az ajánlás: {inst}")
    r = alespec(ctx, root, "plugin", "schema", "zap", "--json")
    expect(r, 2, "install-plugin", problems=problems, label="nem telepített kód")
    return done(ctx, problems)


def _plugin_conventions_keep(ctx):
    """A `plugin setup` a `conventions.md` referencia-sorát csak akkor írja, ha az érték (a mutatók
    listája) változott: ugyanaz az URL → a sor a magyarázó farkával együtt marad, és nem szerepel a
    változott sorok között; más URL → csak az a sor cserélődik; a fájl vége (a záró üres sor is) marad."""
    problems = []
    root, err = _with_codes(ctx, ("confluence-docbridge",))
    if err:
        return Result("fail", err)
    lld = "https://x.atlassian.net/wiki/spaces/D/pages/1/LLD"
    conv = ("# Projekt konvenciók\n\n**Konvenciók formátuma:** 10\n\n## Projekt referenciák\n\n"
            f"- **LLD (Low Level Design):** {lld} — az időszolgáltatás terve, a `design-input` olvassa.\n"
            "- **HLD (High Level Design):** nincs\n\n## Más\n\nszöveg\n\n")
    path = root / "conventions.md"
    path.write_text(conv, encoding="utf-8")
    ans = {"identifier": "ATLASSIAN", "use": "design-input", "conventions:lld": [lld]}
    r = alespec(ctx, root, "plugin", "setup", "confluence-docbridge", "--answers",
                str(_answers_file(ctx, "keep", ans)), "--yes", "--no-check")
    expect(r, 0, "✓", problems=problems, label="setup, ugyanaz az LLD")
    if path.read_text(encoding="utf-8") != conv:
        problems.append("ugyanazzal az LLD-vel is változott a `conventions.md`")
    if "conventions.md: LLD" in (r.stdout or ""):
        problems.append("a változatlan LLD-sor a változott sorok között áll")
    ans = {"conventions:lld": ["https://x.atlassian.net/wiki/spaces/D/pages/2/LLD-v2"]}
    r = alespec(ctx, root, "plugin", "update", "01-docbridge-design-input", "--answers",
                str(_answers_file(ctx, "keep2", ans)), "--yes", "--no-check")
    expect(r, 0, problems=problems, label="update, új LLD")
    got = path.read_text(encoding="utf-8")
    want = conv.replace(f"{lld} — az időszolgáltatás terve, a `design-input` olvassa.",
                        "https://x.atlassian.net/wiki/spaces/D/pages/2/LLD-v2")
    if got != want:
        problems.append(f"az új LLD után a fájl nem csak abban a sorban változott: {got[-300:]!r}")
    return done(ctx, problems)


CASES = [
    ("alespec-cli/help", _help),
    ("alespec-cli/wrapper-branches", _wrapper_branches),
    ("alespec-cli/level1", _level1),
    ("alespec-cli/shared-file", _shared_file),
    ("alespec-cli/plugin-setup-all", _plugin_setup_all),
    ("alespec-cli/plugin-manage", _plugin_manage),
    ("alespec-cli/plugin-update-set", _plugin_update_set),
    ("alespec-cli/plugin-conventions-keep", _plugin_conventions_keep),
    ("alespec-cli/plugin-jira-root", _plugin_jira_root),
    ("alespec-cli/plugin-url-normalize", _plugin_url_normalize),
    ("alespec-cli/plugin-secret-prompt", _plugin_secret_prompt),
    ("alespec-cli/plugin-reuse-previous", _plugin_reuse_previous),
    ("alespec-cli/plugin-groups", _plugin_groups),
    ("alespec-cli/menu", _menu),
    ("alespec-cli/setup-engine-training", _setup_engine_training),
    ("alespec-cli/plugin-schema", _plugin_schema),
    ("alespec-cli/ci-agent-registry", _ci_agent_registry),
    ("alespec-cli/agent-default", _agent_default),
    ("alespec-cli/agent-model-calls", _agent_model_calls),
    ("alespec-cli/agent-m9-tty", _agent_m9_tty),
    ("alespec-cli/doctor-secrets", _doctor_secrets),
    ("alespec-cli/test-latest", _test_latest),
    ("alespec-cli/setup-engine", _setup_engine),
]
