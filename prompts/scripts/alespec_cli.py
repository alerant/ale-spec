#!/usr/bin/env python3
"""`./alespec` — a projekt parancssora (a gyökérben álló `alespec` / `alespec.ps1` burok hívja).

A burok megkeresi egy telepített platform scripts-mappáját, és ezt a modult futtatja Python
3.9+-szal. Itt a parancsok: mindegyik egy meglévő scriptet hív (nem duplikálja), vagy egy kis,
saját logikát futtat. Minden kiírás a nyelvi tábla `ui` részéből jön, a projekt nyelvén.

    ./alespec help                       a parancsok és a fázis-skillek
    ./alespec version [--verify|--check] a telepített ale-spec verziója (`alespec-version.py`)
    ./alespec status [ciklus]            a ciklusok fázis-állapota (`cycle-status.py`)
    ./alespec gate [--skill <fázis>]     miért nem indul egy fázis (`main-ahead-check.py`)
    ./alespec export-doc [...]           PDF export (`export-doc.py`)
    ./alespec tls [...]                  helyi TLS-tanúsítványok (`local-tls.py`)

A többi parancsot (`plugin`, `agent`, `doctor`, `secrets`, `test`, `setup-engine`) a saját
moduljuk regisztrálja (`COMMANDS`).

Paraméter nélkül, terminálban a parancsok menüje nyílik (`alespec_menu.py`: nyilakkal, kiemelt sorral,
visszalépéssel); nem terminálban (ágens, CI) vagy `ALESPEC_NO_MENU=1` mellett a súgó.

Kilépő kód: a hívott script kódja; ismeretlen parancs `2`.
"""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

from lang_keys import command_prefix, ui

HERE = Path(__file__).resolve().parent

# A platformok rögzített sorrendje (a burok is ezt járja): (platform, a keret-mappa, a skillek mappája).
PLATFORMS = (("claude", ".claude", ".claude/skills"), ("antigravity", ".agents", ".agents/skills"),
             ("codex", ".codex", ".agents/skills"), ("copilot", ".github", ".github/skills"),
             ("cursor", ".cursor", ".cursor/skills"))
INSTALL_FILE = "alespec-install.json"


def project_root():
    """A projekt gyökere: telepítve a scripts-mappa nagyszülője (`<projekt>/.claude/scripts`);
    a forrásfában (tesztek) az `ALESPEC_PROJECT` vagy a munkakönyvtár."""
    env = os.environ.get("ALESPEC_PROJECT")
    if env:
        return Path(env).resolve()
    if (HERE.parent / INSTALL_FILE).is_file():
        return HERE.parent.parent
    return Path.cwd().resolve()


def caller_path(value):
    """A felhasználó által megadott út abszolútan (a hívás munkakönyvtárához képest)."""
    p = Path(value)
    return p if p.is_absolute() else (Path.cwd() / p).resolve()


def installed_platforms(root=None):
    """[(platform, keret-mappa)] a rögzített sorrendben — ahol nyilvántartás és `alespec_cli.py` áll."""
    root = Path(root or project_root())
    out = []
    for name, base, _skills in PLATFORMS:
        reg = root / base / INSTALL_FILE
        if not reg.is_file():
            continue
        try:
            data = json.loads(reg.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
        plat = data.get("platform") if isinstance(data, dict) else None
        if plat and plat.startswith("antigravity"):
            plat_ok = name == "antigravity"
        else:
            plat_ok = plat in (None, name)
        if plat_ok and (root / base / "scripts" / "alespec_cli.py").is_file():
            out.append((plat or name, base))
    return out


def run_script(name, args, root=None):
    """Egy szomszéd script futtatása a projekt gyökerében; a kilépő kódja."""
    sys.stdout.flush()
    r = subprocess.run([sys.executable, str(HERE / name), *args], cwd=str(root or project_root()))
    return r.returncode


def entry():
    """A burok neve a platformon (a súgóban és a javaslatokban)."""
    return ".\\alespec.ps1" if os.name == "nt" and not os.environ.get("MSYSTEM") else "./alespec"


# ── a parancsok ────────────────────────────────────────────────────────────────
# név → (kezelő, a súgó leírásának `ui` kulcsa, a használat `ui` kulcsa vagy None)
COMMANDS = {}


def command(name, desc_key, usage_key=None):
    def deco(fn):
        COMMANDS[name] = (fn, desc_key, usage_key)
        return fn
    return deco


@command("version", "cli_desc_version")
def _version(args):
    return run_script("alespec-version.py", args)


@command("status", "cli_desc_status")
def _status(args):
    return run_script("cycle-status.py", args)


@command("gate", "cli_desc_gate", "cli_usage_gate")
def _gate(args):
    args = list(args)
    if "--skill" in args:
        i = args.index("--skill")
        if i + 1 < len(args) and not args[i + 1].startswith("as-"):
            args[i + 1] = "as-" + args[i + 1]
    return run_script("main-ahead-check.py", args)


@command("export-doc", "cli_desc_export_doc")
def _export_doc(args):
    return run_script("export-doc.py", args)


@command("tls", "cli_desc_tls")
def _tls(args):
    return run_script("local-tls.py", args)


_FM_DESC = re.compile(r'^description:\s*"?(.*?)"?\s*$', re.MULTILINE)
_FM_NAME = re.compile(r'^name:\s*"?([\w.-]+)"?\s*$', re.MULTILINE)


def installed_skills(root=None):
    """[(név, leírás)] — a telepített fázis- és segéd-skillek (az első platform skill-mappájából)."""
    root = Path(root or project_root())
    for name, base, skills in PLATFORMS:
        folder = root / skills
        if not (root / base / INSTALL_FILE).is_file() or not folder.is_dir():
            continue
        out = []
        for f in sorted(folder.glob("as-*/SKILL.md")):
            text = f.read_text(encoding="utf-8", errors="replace")
            head = text.split("\n---", 2)[0] if text.startswith("---") else ""
            m = _FM_DESC.search(head)
            n = _FM_NAME.search(head)
            out.append((n.group(1) if n else f.parent.name, (m.group(1) if m else "").replace('\\"', '"')))
        if out:
            return out
    return []


@command("help", "cli_desc_help")
def _help(args):
    e = entry()
    print(ui("cli_help_title", entry=e))
    print()
    print(ui("cli_help_commands"))
    width = max(len(n) for n in COMMANDS)
    for name in sorted(COMMANDS):
        _fn, desc_key, usage_key = COMMANDS[name]
        if name == "setup-engine":
            continue
        print(f"  {e} {name.ljust(width)}  {ui(desc_key)}")
        if usage_key:
            print(f"  {' ' * (len(e) + width + 3)}{ui(usage_key, entry=e)}")
    skills = installed_skills()
    if skills:
        print()
        print(ui("cli_help_skills"))
        sw = max(len(n) for n, _ in skills)
        for name, desc in skills:
            short = desc if len(desc) <= 100 else desc[:97] + "…"
            print(f"  {command_prefix()}{name.ljust(sw)}  {short}")
    print()
    print(ui("cli_help_more", entry=e))
    return 0


def _load_extensions():
    """A saját modulú parancsok (`plugin`, `agent`, …) regisztrációja — ami még nincs telepítve,
    az kimarad."""
    for mod in ("alespec_plugin_cli", "agent_call", "alespec_doctor", "setup_engine_cli"):
        if (HERE / f"{mod}.py").is_file():
            __import__(mod)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    sys.path.insert(0, str(HERE))
    sys.modules.setdefault("alespec_cli", sys.modules[__name__])
    _load_extensions()
    if not argv and (HERE / "alespec_menu.py").is_file():
        import alespec_menu
        if alespec_menu.available():
            return alespec_menu.run()
    if not argv or argv[0] in ("-h", "--help"):
        return _help([])
    name, rest = argv[0], argv[1:]
    if name not in COMMANDS:
        print(ui("cli_unknown_command", name=name, entry=entry()), file=sys.stderr)
        return 2
    return COMMANDS[name][0](rest) or 0


if __name__ == "__main__":
    sys.exit(main())
