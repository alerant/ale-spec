#!/usr/bin/env python3
"""The prerequisite check of an MCP plugin: is the MCP server added on the chosen agent, and is the user
signed in there.

The framework's `./alespec plugin setup` / `update` runs it right after the `server` question
(`prereq_after` in `setup.json`), on the agent the user chose, only in a terminal, with the terminal's
stdin and stdout:

    prereq.py --agent copilot --root <project> --lang en --settings '{"server": "atlassian", ...}'

It asks the agent's own command line (no secret is read): `claude mcp list` (added; connected or needs
authentication), `codex mcp list --json` (`auth_status`), `copilot mcp list --json` (added only — Copilot
shows no sign-in state). If something is missing it prints the steps, to be done in another terminal in
the project root, and waits: Enter checks again, `s` goes on anyway, `q` quits.

Exit code: 0 go on, 3 the user quit, 4 the user skipped the check (to do it later). The texts are in `lang/<lang>/setup.json` (`prereq`).
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OK, MISSING, LOGIN, UNKNOWN, NO_CLI = "ok", "missing", "login", "unknown", "no-cli"
ATLASSIAN_URL = "https://mcp.atlassian.com/v1/mcp"
CLI = {"claude": "claude", "copilot": "copilot", "codex": "codex"}


def texts(lang):
    for code in (lang, "en"):
        try:
            data = json.loads((HERE / "lang" / code / "setup.json").read_text(encoding="utf-8"))
            if isinstance(data.get("prereq"), dict):
                return data["prereq"]
        except (OSError, ValueError):
            continue
    return {}


T = {}


def t(key, **fmt):
    text = T.get(key, key)
    return text.format(**fmt) if fmt else text


def norm(name):
    name = (name or "").lower()
    if name.startswith("claude.ai "):
        name = name[len("claude.ai "):]
    return re.sub(r"[^a-z0-9]", "", name)


def run(cmd, root, timeout=90):
    try:
        r = subprocess.run(cmd, cwd=str(root), capture_output=True, text=True, timeout=timeout,
                           stdin=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        return None
    return (r.stdout or "") + "\n" + (r.stderr or "")


def _json_from(out, opener):
    if not out or opener not in out:
        return None
    try:
        return json.loads(out[out.index(opener):])
    except ValueError:
        return None


def state(platform, server, root):
    """(state, detail) of the server on one platform."""
    want = norm(server)
    exe = CLI.get(platform)
    if not exe:
        return UNKNOWN, t("no_cli_check")
    if not shutil.which(exe):
        return NO_CLI, t("cli_missing", exe=exe)
    if platform == "claude":
        # `claude mcp get <name>` checks one server (1-2 s); `claude mcp list` checks every server's
        # connection (half a minute or more) — only when the name is not found directly
        for name in dict.fromkeys([server, server.lower(), "claude.ai " + server[:1].upper() + server[1:]]):
            out = run([exe, "mcp", "get", name], root, timeout=60) or ""
            if "Status:" not in out:
                continue
            status = out.split("Status:", 1)[1].splitlines()[0]
            if "Needs authentication" in status:
                return LOGIN, t("needs_login")
            if "Connected" in status:
                return OK, t("connected")
            return LOGIN, t("not_connected")
        print("    " + t("checking_all", exe=exe), flush=True)
        out = run([exe, "mcp", "list"], root)
        if out is None:
            return UNKNOWN, t("list_failed", exe=exe)
        for line in out.splitlines():
            if ":" not in line or norm(line.split(":", 1)[0].strip()) != want:
                continue
            if "Needs authentication" in line:
                return LOGIN, t("needs_login")
            if "Connected" in line:
                return OK, t("connected")
            return LOGIN, t("not_connected")
        return MISSING, t("not_added")
    if platform == "codex":
        servers = _json_from(run([exe, "mcp", "list", "--json"], root), "[")
        if not isinstance(servers, list):
            return UNKNOWN, t("list_failed", exe=exe)
        for srv in servers:
            if norm(srv.get("name")) == want:
                if not srv.get("enabled", True):
                    return MISSING, t("disabled")
                if srv.get("auth_status") == "not_logged_in":
                    return LOGIN, t("needs_login")
                return OK, t("added")
        return MISSING, t("not_added")
    data = _json_from(run([exe, "mcp", "list", "--json"], root), "{")   # copilot
    if not isinstance(data, dict):
        return UNKNOWN, t("list_failed", exe=exe)
    for name, srv in (data.get("mcpServers") or {}).items():
        if norm(name) == want:
            if isinstance(srv, dict) and srv.get("enabled") is False:
                return MISSING, t("disabled")
            return UNKNOWN, t("added_login_unknown")
    return MISSING, t("not_added")


PROBE_OK, PROBE_FAIL = "ALESPEC-MCP-OK", "ALESPEC-MCP-FAIL"
PROBE_PROMPT = (
    "Call exactly one tool of the MCP server `{server}`: the cheapest one that needs the user to be signed in "
    "(for Atlassian the current user's info or the accessible resources). Do nothing else: no file, no other "
    "tool. If the call returns data, reply with the single line " + PROBE_OK + ". If the server or the tool is "
    "missing, the call fails or asks for a sign-in, reply with the single line " + PROBE_FAIL + ": <the reason "
    "in a few words>.")


def probe(platform, server, root):
    """The sign-in, measured: one non-interactive call of the agent that calls a tool of the server (Copilot
    shows the sign-in nowhere else). → (True, "") or (False, the reason)."""
    if platform != "copilot" or not shutil.which("copilot"):
        return False, t("probe_unsupported")
    print("    " + t("probing", agent=platform), flush=True)
    out = run(["copilot", "-p", PROBE_PROMPT.format(server=server), "--allow-all-tools"], root, timeout=180)
    if out is None:
        return False, t("probe_timeout")
    if PROBE_OK in out and PROBE_FAIL not in out:
        return True, ""
    m = re.search(re.escape(PROBE_FAIL) + r":?\s*(.*)", out)
    return False, (m.group(1).strip()[:200] if m and m.group(1).strip() else t("probe_no_answer"))


def steps(platform, server, st):
    url = ATLASSIAN_URL if "atlassian" in norm(server) else "<" + t("url_placeholder") + ">"
    add = {
        "claude": f"claude mcp add --transport http --scope project {server} {url}",
        "copilot": f"copilot mcp add --transport http {server} {url}",
        "codex": f"codex mcp add {server} --url {url}",
    }.get(platform)
    login = {
        "claude": t("login_claude", server=server),
        "copilot": t("login_copilot", server=server),
        "codex": f"codex mcp login {server}",
    }.get(platform, t("login_ide", server=server))
    out = []
    if st == NO_CLI:
        out.append(t("step_cli", platform=platform))
    if st in (MISSING, NO_CLI):
        out.append(t("step_add", cmd=add) if add else t("step_add_ide", server=server))
    out.append(t("step_login", how=login))
    return out


def check(server, root, platform):
    """0 go on, 3 quit."""
    while True:
        print()
        print(t("checking", server=server, agent=platform), flush=True)
        st, detail = state(platform, server, root)
        print(t("head", server=server, agent=platform))
        mark = {OK: "✔", UNKNOWN: "?"}.get(st, "✘")
        print(f"    {mark} {detail}")
        if st == OK:
            return 0
        print()
        print(t("todo_head", root=root))
        for n, step in enumerate(steps(platform, server, st), 1):
            print(f"    {n}. {step}")
        can_probe = st == UNKNOWN and platform == "copilot"
        while True:
            print()
            key = "wait_probe" if can_probe else ("wait_unknown" if st == UNKNOWN else "wait")
            try:
                raw = input(t(key, agent=platform) + " ").strip().lower()
            except EOFError:
                return 3
            if raw == "q":
                return 3
            if raw == "s":                       # skipped: the framework reminds of it at the end
                print("    " + t("skipped", agent=platform))
                return 4
            if st == UNKNOWN and raw == "":
                return 0
            if raw == "t" and can_probe:
                ok, why = probe(platform, server, root)
                if ok:
                    print(f"    ✔ {t('probe_ok')}")
                    return 0
                print(f"    ✘ {t('probe_fail', why=why)}")
                continue
            break


def main(argv):
    ap = argparse.ArgumentParser(prog="prereq.py")
    ap.add_argument("--agent", required=True)
    ap.add_argument("--root", default=".")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--settings", default="{}")
    a = ap.parse_args(argv)
    T.update(texts(a.lang))
    try:
        settings = json.loads(a.settings)
    except ValueError:
        settings = {}
    server = settings.get("server") if isinstance(settings, dict) else None
    if not isinstance(server, str) or not server.strip():
        return 0
    return check(server.strip(), Path(a.root), a.agent)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
