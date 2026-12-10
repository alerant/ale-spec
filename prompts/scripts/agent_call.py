#!/usr/bin/env python3
"""Nem interaktív modellhívás a projekt alapértelmezett ágensével (a `./alespec` része).

    ./alespec agent show              az alapértelmezett ágens, honnan jön, a CLI-je és a modellje
    ./alespec agent set <platform>    a választás: `.alespec-env/agent.local.env` (nem követett,
                                      fejlesztőnként; `ALESPEC_DEFAULT_AGENT=<platform>`)

**Az alapértelmezett ágens** a `.alespec-env/agent.local.env` választása, ha az a platform
telepítve van; különben a telepített platformok közül az első a rögzített sorrendben (claude,
antigravity, codex, copilot, cursor). **A modell** a platform nyilvántartásának `ci_agent`
kulcsa (`<platform-mappa>/alespec-install.json`; a telepítő a `models.json` `<platform>.ci_agent`
értékéből írja); hiányában a CLI saját alapértelmezése.

**A hívás** (`call`) a CI-futtató mintája szerint (`ci-run-skill.sh`), platformonként:

    claude       claude -p <prompt> --permission-mode acceptEdits --allowedTools Read,Write,Edit,Glob,Grep [--model m] [--effort e]
    codex        codex exec --sandbox workspace-write --skip-git-repo-check -C <projekt> [-m m] [-c model_reasoning_effort="e"] <prompt>
    copilot      copilot -p <prompt> --allow-all-tools [--model m] [--reasoning-effort e]
    cursor       cursor-agent -p <prompt> --force [--model m[effort=e]]
    antigravity  agy -p <prompt> --output-format stream-json [--model m]

Az ágens kilépő kódja nem verdikt (a `cursor-agent` hitelesítési hiba után is `exit 0`, az `agy`
engedély nélküli eszköznél csendben kihagy): **a kimenet mindig egy fájl**, amelyet a hívó a
saját sémájához mér. Hibás vagy hiányzó fájl → egy újrapróba (a hibával a promptban), utána
`None` — a hívó tartaléka következik. A hívás sosem blokkol: nincs CLI, lejár az idő → `None`.

A gyerek-folyamat két környezeti változót is kap (a valódi CLI nem olvassa; a tesztek csonkja
igen): `ALESPEC_AGENT_OUT` (a kimeneti fájl útja) és `ALESPEC_AGENT_TASK` (a feladat neve).
Az `ALESPEC_NO_MODEL=1` minden hívást kikapcsol (a tartalék fut).
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import alespec_cli as cli
from lang_keys import ui

AGENT_LOCAL_ENV = ".alespec-env/agent.local.env"
ENV_KEY = "ALESPEC_DEFAULT_AGENT"
CLI_BIN = {"claude": "claude", "antigravity": "agy", "codex": "codex", "copilot": "copilot",
           "cursor": "cursor-agent"}
ORDER = ("claude", "antigravity", "codex", "copilot", "cursor")
OUT_DIR = ".alespec-requests"
LOG_NAME = "agent-call.log"
DEFAULT_TIMEOUT = 600
# Mérve 2026-12-07 (M9): a háttérben (`-p` / `exec`) futó munkamenet látja-e a projekt MCP-szervereit.
# claude: igen (`.mcp.json`); antigravity: igen (`.agents/mcp_config.json`); codex: semmit;
# copilot: csak a felhasználói szervereket, a projekt fájljáét nem; cursor: nem mérhető (nincs
# belépve) — ahol nem igen, ott az eszközlista kézi.
SEES_PROJECT_MCP = ("claude", "antigravity")


def _name(platform):
    return "antigravity" if (platform or "").startswith("antigravity") else platform


def installed(root=None):
    """[(ágens, keret-mappa)] a rögzített sorrendben."""
    seen, out = set(), []
    for plat, base in cli.installed_platforms(root):
        n = _name(plat)
        if n not in seen:
            seen.add(n)
            out.append((n, base))
    return sorted(out, key=lambda x: ORDER.index(x[0]) if x[0] in ORDER else 99)


def saved_choice(root=None):
    path = Path(root or cli.project_root()) / AGENT_LOCAL_ENV
    if not path.is_file():
        return None
    value = None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith(ENV_KEY + "="):
            value = line.split("=", 1)[1].strip()
    return value or None


def default_agent(root=None):
    """(ágens, keret-mappa, forrás) — forrás: `agent` (a parancs `--agent`-je), `file` (a választás), `first`
    (az első telepített);
    (None, None, None), ha nincs telepített platform."""
    inst = installed(root)
    if not inst:
        return None, None, None
    chosen = cli.chosen_agent()                 # `./alespec … --agent X`: that agent, for this command
    for n, base in inst:
        if chosen and n == chosen:
            return n, base, "agent"
    choice = saved_choice(root)
    for n, base in inst:
        if n == choice:
            return n, base, "file"
    return inst[0][0], inst[0][1], "first"


def model_of(root, base):
    """A platform nyilvántartásának `ci_agent` párja: (modell vagy None, effort vagy None)."""
    try:
        data = json.loads((Path(root) / base / cli.INSTALL_FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None, None
    entry = data.get("ci_agent") if isinstance(data, dict) else None
    if not isinstance(entry, dict):
        return None, None
    return entry.get("model") or None, entry.get("effort") or None


def build_command(agent, prompt, model=None, effort=None, root="."):
    """A nem interaktív hívás argv-je (a `ci-run-skill.sh` mintája; a Codexé a `codex exec`)."""
    if agent == "claude":
        argv = ["claude", "-p", prompt, "--permission-mode", "acceptEdits",
                "--allowedTools", "Read,Write,Edit,Glob,Grep"]
        if model:
            argv += ["--model", model]
        if effort:
            argv += ["--effort", effort]
        return argv
    if agent == "codex":
        argv = ["codex", "exec", "--sandbox", "workspace-write", "--skip-git-repo-check", "-C", str(root)]
        if model:
            argv += ["-m", model]
        if effort:
            argv += ["-c", f'model_reasoning_effort="{effort}"']
        return argv + [prompt]
    if agent == "copilot":
        argv = ["copilot", "-p", prompt, "--allow-all-tools"]
        if model:
            argv += ["--model", model]
        if effort:
            argv += ["--reasoning-effort", effort]
        return argv
    if agent == "cursor":
        argv = ["cursor-agent", "-p", prompt, "--force"]
        if model:
            argv += ["--model", f"{model}[effort={effort}]" if effort and model != "auto" else model]
        return argv
    if agent == "antigravity":
        argv = ["agy", "-p", prompt, "--output-format", "stream-json"]
        if model:
            argv += ["--model", model]
        return argv
    raise ValueError(agent)


def sees_project_mcp(root=None, server=None):
    """(ágens, igaz/hamis): az alapértelmezett ágens háttér-munkamenete látja-e a(z) `server` MCP-szervert.
    A claude és az antigravity a projektéit is látja; a copilot csak a felhasználói szintűeket (mérve:
    a `copilot -p` a `~/.copilot/mcp-config.json` szerverét eléri, a projekt `.mcp.json`-jáét nem) — ezért ott
    a `copilot mcp list --json` mondja meg, felhasználói-e a szerver."""
    agent, _base, _src = default_agent(root)
    if agent in SEES_PROJECT_MCP:
        return agent, True
    if agent == "copilot" and server and shutil.which("copilot"):
        try:
            r = subprocess.run(["copilot", "mcp", "list", "--json"], cwd=str(root or cli.project_root()),
                               capture_output=True, text=True, timeout=60, stdin=subprocess.DEVNULL)
            text = r.stdout or ""
            data = json.loads(text[text.index("{"):]) if "{" in text else {}
        except (OSError, subprocess.SubprocessError, ValueError):
            data = {}
        for name, srv in ((data.get("mcpServers") or {}) if isinstance(data, dict) else {}).items():
            if name.lower() == server.lower() and isinstance(srv, dict):
                return agent, srv.get("source") == "user" and srv.get("enabled") is not False
    return agent, False


def disabled():
    return os.environ.get("ALESPEC_NO_MODEL", "").strip() not in ("", "0")


def call(task, prompt, parse, root=None, timeout=DEFAULT_TIMEOUT):
    """Egy nem interaktív hívás: a modell a kimenetét egy fájlba írja, a `parse(szöveg)` méri
    (értéket ad, vagy `ValueError`-t az okkal). Egy újrapróba; utána (vagy CLI nélkül) `None`.
    A kiírás egy-egy sor a projekt nyelvén (mit hív, és ha a tartalék jön, miért)."""
    root = Path(root or cli.project_root())
    if disabled():
        return None
    agent, base, _src = default_agent(root)
    if not agent:
        print("  " + ui("agc_no_agent"))
        return None
    binary = CLI_BIN[agent]
    if not shutil.which(binary):
        print("  " + ui("agc_no_cli", agent=agent, bin=binary))
        return None
    model, effort = model_of(root, base)
    out_dir = root / OUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"agent-{task}.json"
    log = out_dir / LOG_NAME
    error = None
    for attempt in (1, 2):
        if out.exists():
            out.unlink()
        rel = out.relative_to(root).as_posix()
        text = (prompt.replace("{out}", rel)
                + f"\n\nWrite the result ONLY into the file `{rel}` (relative to the project root), as described "
                  "above. Do not change any other file and do not run git.")
        if error:
            text += f"\n\nThe previous attempt was rejected: {error}. Write the file again, correctly."
        argv = build_command(agent, text, model, effort, root)
        print("  " + ui("agc_calling", agent=agent, model=model or ui("agc_cli_default"), attempt=attempt))
        env = dict(os.environ, ALESPEC_AGENT_OUT=str(out), ALESPEC_AGENT_TASK=task)
        try:
            r = subprocess.run(argv, cwd=str(root), env=env, stdin=subprocess.DEVNULL, capture_output=True,
                               text=True, timeout=timeout)
            with open(log, "a" if attempt == 2 else "w", encoding="utf-8") as f:
                f.write(f"$ {' '.join(argv[:1] + ['…'])} (attempt {attempt}, exit {r.returncode})\n")
                f.write((r.stdout or "")[-4000:] + "\n" + (r.stderr or "")[-4000:] + "\n")
        except (OSError, subprocess.TimeoutExpired) as e:
            error = str(e)
            continue
        try:
            value = parse(out.read_text(encoding="utf-8"))
        except OSError:
            error = f"the file {rel} was not written"
            continue
        except ValueError as e:
            error = str(e)
            continue
        return value
    print("  " + ui("agc_fallback", agent=agent, why=error or "?", log=f"{OUT_DIR}/{LOG_NAME}"))
    return None


def parse_json_object(text):
    try:
        data = json.loads(text)
    except ValueError as e:
        raise ValueError(f"not JSON ({e})")
    if not isinstance(data, dict):
        raise ValueError("not a JSON object")
    return data


# ── a parancsok ────────────────────────────────────────────────────────────────

def _show(args):
    root = cli.project_root()
    agent, base, src = default_agent(root)
    if not agent:
        print(ui("agc_no_agent"))
        return 1
    model, effort = model_of(root, base)
    where = shutil.which(CLI_BIN[agent])
    print(ui("agc_show", agent=agent,
             source=ui("agc_src_file", path=AGENT_LOCAL_ENV) if src == "file" else (ui("agc_src_agent") if src == "agent" else ui("agc_src_first")),
             bin=CLI_BIN[agent], where=where or ui("agc_not_on_path"),
             model=model or ui("agc_cli_default"), effort=effort or "—"))
    others = [n for n, _ in installed(root) if n != agent]
    if others:
        print(ui("agc_show_others", others=", ".join(others), entry=cli.entry()))
    choice = saved_choice(root)
    if choice and choice != agent:
        print(ui("agc_saved_not_installed", choice=choice, path=AGENT_LOCAL_ENV, entry=cli.entry()))
    return 0


def _set(args):
    root = cli.project_root()
    names = [n for n, _ in installed(root)]
    if len(args) != 1 or args[0] not in names:
        print(ui("agc_set_usage", entry=cli.entry(), installed=", ".join(names) or "—"), file=sys.stderr)
        return 2
    path = root / AGENT_LOCAL_ENV
    lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    lines = [ln for ln in lines if not ln.startswith(ENV_KEY + "=")] + [f"{ENV_KEY}={args[0]}"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    gi = root / ".gitignore"
    rules = gi.read_text(encoding="utf-8").splitlines() if gi.is_file() else []
    if AGENT_LOCAL_ENV not in rules:
        gi.write_text("\n".join(rules + [AGENT_LOCAL_ENV]).lstrip("\n") + "\n", encoding="utf-8")
    print(ui("agc_set_done", agent=args[0], path=AGENT_LOCAL_ENV))
    return 0


@cli.command("agent", "cli_desc_agent", "cli_usage_agent")
def _agent(args):
    if not args or args[0] in ("show", "-h", "--help"):
        return _show(args[1:])
    if args[0] == "set":
        return _set(args[1:])
    print(ui("agc_set_usage", entry=cli.entry(), installed=", ".join(n for n, _ in installed()) or "—"),
          file=sys.stderr)
    return 2
