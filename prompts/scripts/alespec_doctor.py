#!/usr/bin/env python3
"""A `./alespec` 2. szintű parancsai: `doctor`, `secrets`, `test` (az `alespec_cli` tölti be).

    ./alespec doctor                     a telepítés és a beállítás állapota; hibánál a javító parancs
    ./alespec secrets                    a szükséges titok-nevek, és hogy be vannak-e állítva (érték nélkül)
    ./alespec test <kategória> [env]     a projekt-szintű tesztfuttatás (`/as-run-tests` gépies része)

**`doctor`** csak olvas és kiír: a Python verziója, a platform-mappák és a nyilvántartásuk
(`alespec-install.json`, a fájllista épsége — `alespec-version.py --verify`), a plugin-kódok és
-példányok, a `conventions.md` formátum-jelölője, az alapértelmezett ágens CLI-je és a git-remote.
Minden hiba mellé a javító parancsot írja. Kilépő kód: `0` ép (figyelmeztetés lehet), `1` van hiba.

**`secrets`** a példányok configjainak `*_env` mezőiből gyűjti a titok-neveket, és megmondja,
honnan jön az értéke (környezeti változó, a `.alespec-secrets/` egy fájlja, üres hely, vagy
sehol), és kell-e a CI-ben is (`skip_in_ci` nélkül). **Értéket soha nem ír ki.** Kilépő kód: `0`,
ha minden név be van állítva, különben `1`.

**`test`** az UTC időbélyegből képzi a futás mappáját (`test-runs/<kategória>/<YYYY-MM-DDTHH-MMZ>/<env>`),
és a `run-tests.py --table-source conventions`-t hívja; a `test-runs/latest.json`-t a `run-tests.py`
írja. A leltár-illesztés (a `docs-generated/test-inventory/` tételei) modell-ítélet: ha van leltár,
a záró sor a `/as-run-tests` skillt ajánlja. Kilépő kód: a `run-tests.py`-é.
"""

import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import alespec_cli as cli
from lang_keys import command_prefix, ui

MIN_PYTHON = (3, 9)
OK, WARN, ERR = "✓", "⚠", "✗"


class Report:
    def __init__(self):
        self.errors = 0
        self.warnings = 0

    def line(self, mark, text, fix=None):
        if mark == ERR:
            self.errors += 1
        elif mark == WARN:
            self.warnings += 1
        print(f"  {mark} {text}")
        if fix:
            print("      → " + fix)


# ── doctor ─────────────────────────────────────────────────────────────────────

def _check_python(rep):
    v = sys.version_info
    text = ui("doc_python", version=f"{v.major}.{v.minor}.{v.micro}")
    rep.line(OK if v[:2] >= MIN_PYTHON else ERR, text,
             None if v[:2] >= MIN_PYTHON else ui("doc_python_fix", min="3.9"))


def _check_platforms(rep, root):
    found = False
    for name, base, _skills in cli.PLATFORMS:
        folder = root / base
        reg = folder / cli.INSTALL_FILE
        has_scripts = (folder / "scripts" / "alespec_cli.py").is_file()
        if not reg.is_file():
            if has_scripts:
                rep.line(ERR, ui("doc_platform_no_registry", platform=name, path=f"{base}/{cli.INSTALL_FILE}"),
                         ui("doc_fix_reinstall", platform=name))
            continue
        try:
            data = json.loads(reg.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError
        except (OSError, ValueError):
            rep.line(ERR, ui("doc_platform_bad_registry", path=f"{base}/{cli.INSTALL_FILE}"),
                     ui("doc_fix_reinstall", platform=name))
            continue
        plat = data.get("platform") or name
        if plat.startswith("antigravity") != (name == "antigravity"):
            continue
        found = True
        script = folder / "scripts" / "alespec-version.py"
        if not script.is_file():
            rep.line(ERR, ui("doc_platform_no_scripts", platform=plat, path=f"{base}/scripts/"),
                     ui("doc_fix_reinstall", platform=name))
            continue
        r = subprocess.run([sys.executable, str(script), "--verify"], cwd=str(root), capture_output=True,
                           text=True)
        if r.returncode == 0:
            rep.line(OK, ui("doc_platform_ok", platform=plat, version=_version_of(data)))
        else:
            rep.line(ERR, ui("doc_platform_files", platform=plat),
                     ui("doc_fix_verify", entry=cli.entry()) + " · " + ui("doc_fix_reinstall", platform=name))
    if not found:
        rep.line(ERR, ui("doc_no_platform"), ui("doc_fix_reinstall", platform="<platform>"))


def _version_of(data):
    return data.get("version") or "@".join(x for x in (data.get("branch"), (data.get("commit") or "")[:7]) if x) \
        or "?"


def _check_plugins(rep, root):
    try:
        import plugin_loader as pl
    except ImportError:
        return
    codes = pl.installed_codes()
    bad = {n: c for n, c in codes.items() if isinstance(c, Exception)}
    for name, err in sorted(bad.items()):
        rep.line(ERR, ui("doc_code_bad", code=name, err=str(err).splitlines()[0]),
                 ui("doc_fix_install_plugin", code=name))
    legacy = pl.legacy_message(root)
    if legacy:
        rep.line(ERR, legacy)
    insts = pl.instances(root)
    broken = 0
    for inst in insts:
        if inst.errors:
            broken += 1
            code = (inst.config or {}).get("plugin") if isinstance(inst.config, dict) else None
            fix = (ui("doc_fix_install_plugin", code=code) if code and code not in codes
                   else ui("doc_fix_plugin_update", entry=cli.entry(), name=inst.name))
            rep.line(ERR, ui("doc_instance_bad", name=inst.name, err=inst.errors[0]), fix)
        for w in inst.warnings:
            rep.line(WARN, f"{inst.name}: {w}")
    for problem in pl.group_problems(root):
        rep.line(WARN, problem)
    # the code and the instances are per agent (`.alespec-plugins/instance/`): only the running (chosen) agent's
    # instances are checked here — another agent's with `--agent <agent>`
    rep.line(OK if not bad and not broken else WARN,
             ui("doc_plugins", codes=len(codes) - len(bad), instances=len(insts) - broken))


def _check_conventions(rep, root):
    from doc_parsers import CONVENTIONS_FORMAT, format_marker
    path = root / "conventions.md"
    if not path.is_file():
        rep.line(WARN, ui("doc_conv_missing"), ui("doc_fix_setup", prefix=command_prefix()))
        return
    marker = format_marker(path.read_text(encoding="utf-8", errors="replace"))
    if marker is None or marker < CONVENTIONS_FORMAT:
        rep.line(ERR, ui("doc_conv_old", found=marker if marker is not None else "—", want=CONVENTIONS_FORMAT),
                 ui("doc_fix_setup_update", prefix=command_prefix()))
    else:
        rep.line(OK, ui("doc_conv_ok", format=marker))


def _check_agent(rep, root):
    try:
        import agent_call
    except ImportError:
        return
    agent, _base, src = agent_call.default_agent(root)
    if not agent:
        return
    binary = agent_call.CLI_BIN[agent]
    where = shutil.which(binary)
    if where:
        source = ui("agc_src_file", path=agent_call.AGENT_LOCAL_ENV) if src == "file" else (ui("agc_src_agent") if src == "agent" else ui("agc_src_first"))
        rep.line(OK, ui("doc_agent_ok", agent=agent, bin=binary, source=source))
    else:
        rep.line(WARN, ui("doc_agent_no_cli", agent=agent, bin=binary),
                 ui("doc_fix_agent", entry=cli.entry()))


def _check_git(rep, root):
    if not shutil.which("git"):
        rep.line(WARN, ui("doc_git_missing"))
        return
    r = subprocess.run(["git", "-C", str(root), "rev-parse", "--is-inside-work-tree"], capture_output=True, text=True)
    if r.returncode != 0:
        rep.line(WARN, ui("doc_git_no_repo"), "git init")
        return
    r = subprocess.run(["git", "-C", str(root), "remote"], capture_output=True, text=True)
    remotes = [x for x in r.stdout.split() if x]
    if not remotes:
        rep.line(WARN, ui("doc_git_no_remote"), "git remote add origin <URL>")
        return
    url = subprocess.run(["git", "-C", str(root), "remote", "get-url", remotes[0]], capture_output=True,
                         text=True).stdout.strip()
    rep.line(OK, ui("doc_git_ok", remote=remotes[0], url=_no_credentials(url)))


def _check_secret_files(rep, root):
    """The `.alespec-secrets/` folder must stay out of git: a tracked file under it (other than the README) puts
    the tokens into the history — and taking it out of tracking deletes everyone's own copy on their next pull —,
    and a missing or commented-out `.gitignore` rule lets the next `git add` do the same."""
    if not shutil.which("git") or not (root / ".alespec-secrets").is_dir():
        return
    if subprocess.run(["git", "-C", str(root), "rev-parse", "--is-inside-work-tree"], capture_output=True,
                      text=True).returncode != 0:
        return
    tracked = [p for p in subprocess.run(["git", "-C", str(root), "ls-files", "--", ".alespec-secrets/"],
                                         capture_output=True, text=True).stdout.splitlines()
               if p and p != ".alespec-secrets/README.md"]
    if tracked:
        rep.line(ERR, ui("doc_secrets_tracked", files=", ".join(tracked)), ui("doc_secrets_tracked_fix"))
    if subprocess.run(["git", "-C", str(root), "check-ignore", "-q", "--no-index", ".alespec-secrets/local.env"],
                      capture_output=True, text=True).returncode == 1:
        rep.line(ERR, ui("doc_secrets_not_ignored"), ui("doc_secrets_not_ignored_fix"))
    elif not tracked:
        rep.line(OK, ui("doc_secrets_ok"))


def _no_credentials(url):
    if "://" in url and "@" in url.split("://", 1)[1].split("/", 1)[0]:
        scheme, rest = url.split("://", 1)
        return f"{scheme}://{rest.split('@', 1)[1]}"
    return url


@cli.command("doctor", "cli_desc_doctor")
def _doctor(args):
    if args and args[0] in ("-h", "--help"):
        print(ui("cli_desc_doctor"))
        return 0
    root = cli.project_root()
    rep = Report()
    print(ui("doc_title", root=root))
    _check_python(rep)
    _check_platforms(rep, root)
    _check_plugins(rep, root)
    _check_conventions(rep, root)
    _check_agent(rep, root)
    _check_git(rep, root)
    _check_secret_files(rep, root)
    print()
    print(ui("doc_summary_err", errors=rep.errors, warnings=rep.warnings) if rep.errors
          else ui("doc_summary_ok", warnings=rep.warnings))
    return 1 if rep.errors else 0


# ── secrets ────────────────────────────────────────────────────────────────────

def secret_inventory(root):
    """{név: {"instances": [...], "ci": bool}} — a futó (választott) ágens példányainak `*_env` mezőiből
    (`.alespec-plugins/instance/`)."""
    import plugin_loader as pl
    out = {}
    base = pl.instances_dir(root)
    if not base.is_dir():
        return out
    for d in sorted(p for p in base.iterdir() if p.is_dir() and not p.name.startswith(".")):
        try:
            cfg = json.loads((d / "config.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        s = cfg.get("plugin_settings") if isinstance(cfg, dict) else None
        if not isinstance(s, dict):
            continue
        for k, v in sorted(s.items()):
            if k.endswith("_env") and isinstance(v, str) and v.strip():
                e = out.setdefault(v.strip(), {"instances": [], "ci": False})
                e["instances"].append(d.name)
                if s.get("skip_in_ci") is not True and cfg.get("enabled", True) is not False:
                    e["ci"] = True
    return out


def secret_state(root, name):
    """(állapot, hely): `env` · `file` (a fájl neve) · `empty` (üres sor egy fájlban) · `missing`."""
    from secrets_env import ENV_DIR, SECRETS_DIR, parse_line
    if os.environ.get(name):
        return "env", None
    empty = None
    for folder in (SECRETS_DIR, ENV_DIR):
        d = root / folder
        if not d.is_dir():
            continue
        for f in sorted(p for p in d.iterdir() if p.is_file() and p.name != "README.md"):
            try:
                lines = f.read_text(encoding="utf-8").splitlines()
            except (OSError, UnicodeDecodeError):
                continue
            for line in lines:
                parsed = parse_line(line)
                if parsed and parsed[0] == name:
                    if parsed[1]:
                        return "file", f"{folder}/{f.name}"
                    empty = empty or f"{folder}/{f.name}"
    return ("empty", empty) if empty else ("missing", None)


def _secrets_set(root, inv, only):
    """`secrets set [példány]`: a még üres titkok bekérése (terminálon), utána az érintett
    példányok `check`-je — a kapcsolat próbája."""
    import alespec_plugin_cli as pc
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print(ui("sec_set_tty", entry=cli.entry()), file=sys.stderr)
        return 2
    names = sorted(n for n, e in inv.items() if not only or only in e["instances"])
    if only and not names:
        print(ui("sec_set_none_for", name=only, entry=cli.entry()), file=sys.stderr)
        return 2
    pc.prompt_secrets(names, root)
    insts = sorted({i for n in names for i in inv[n]["instances"]} if not only else {only})
    return pc._check(insts, root)


@cli.command("secrets", "cli_desc_secrets", "cli_usage_secrets")
def _secrets(args):
    if args and args[0] in ("-h", "--help"):
        print(ui("cli_desc_secrets"))
        print(ui("cli_usage_secrets", entry=cli.entry()))
        return 0
    root = cli.project_root()
    inv = secret_inventory(root)
    if args and args[0] == "set":
        if len(args) > 2:
            print(ui("cli_usage_secrets", entry=cli.entry()), file=sys.stderr)
            return 2
        if not inv:
            print(ui("sec_none"))
            return 0
        return _secrets_set(root, inv, args[1] if len(args) > 1 else None)
    if not inv:
        print(ui("sec_none"))
        return 0
    print(ui("sec_title"))
    unset = 0
    width = max(len(n) for n in inv)
    for name in sorted(inv):
        state, where = secret_state(root, name)
        if state in ("empty", "missing"):
            unset += 1
        mark = OK if state in ("env", "file") else ERR
        text = {"env": ui("sec_env"), "file": ui("sec_file", path=where),
                "empty": ui("sec_empty", path=where), "missing": ui("sec_missing")}[state]
        ci = ui("sec_ci_yes") if inv[name]["ci"] else ui("sec_ci_no")
        print(f"  {mark} {name.ljust(width)}  {text} · {ci} · {', '.join(inv[name]['instances'])}")
    print()
    print(ui("sec_hint_unset", n=unset, entry=cli.entry()) if unset else ui("sec_all_set"))
    return 1 if unset else 0


# ── test ───────────────────────────────────────────────────────────────────────

def declared_categories(root):
    """A `conventions.md` teszt-futtatás szakaszának kategóriái (a `Teszt-kategóriák` sor), sorrendben."""
    import re
    from doc_parsers import fld, sec, section_body
    path = root / "conventions.md"
    if not path.is_file():
        return []
    body = section_body(path.read_text(encoding="utf-8", errors="replace"), sec("cv_test_execution")) or ""
    m = re.search(r"^\s*\**\s*" + re.escape(fld("f_test_categories")) + r"\s*:?\s*\**\s*:?\s*(.*)$", body, re.M)
    if not m:
        return []
    out = []
    for c in re.split(r"[,;/]+", m.group(1)):
        c = c.strip().strip("`*_ ")
        if c and c not in out and c not in ("—", "-"):
            out.append(c)
    return out


def utc_stamp(now=None):
    return (now or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H-%MZ")


@cli.command("test", "cli_desc_test", "cli_usage_test")
def _test(args):
    root = cli.project_root()
    if not args or args[0] in ("-h", "--help"):
        print(ui("cli_usage_test", entry=cli.entry()))
        cats = declared_categories(root)
        print(ui("tst_categories", categories=", ".join(cats)) if cats
              else ui("tst_no_conventions", prefix=command_prefix()))
        return 0 if args else 2
    category = args[0]
    env = args[1] if len(args) > 1 else "local"
    if env not in ("local", "remote") or len(args) > 2:
        print(ui("cli_usage_test", entry=cli.entry()), file=sys.stderr)
        return 2
    round_dir = f"test-runs/{category}/{utc_stamp()}/{env}"
    (root / round_dir).mkdir(parents=True, exist_ok=True)
    code = cli.run_script("run-tests.py", ["--table-source", "conventions", "--conventions", "conventions.md",
                                           "--round-dir", round_dir, "--only", category], root)
    if code == 2:
        try:
            (root / round_dir).rmdir()
        except OSError:
            pass
    if (root / "docs-generated" / "test-inventory").is_dir():
        print(ui("tst_inventory", prefix=command_prefix(), category=category, env=env))
    return code
