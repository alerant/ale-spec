#!/usr/bin/env python3
"""`./alespec` without arguments, in a terminal — the menu of the commands (called by `alespec_cli.py`).

Arrow keys move (↑/↓, Home/End), the selected row is highlighted; Enter: select, ←/Esc/Backspace: one
level back, q: quit. The levels: the commands → the choices of a command (the `plugin` subcommands → the
installed plugin codes or the instances — the members of a group (`groups.json`) as one row, then "all
together" or one member; the `test` categories → `local` / `remote`; the choices of `agent`, `gate`,
`status`, `secrets`) → the selected command runs, just as if you had typed it (the menu prints the full
command line first, so next time you can type it directly).

Every row has a few-word description next to the command — the menu speaks English only (`TEXT`), whatever
the project's language (the user's decision). On Windows
`msvcrt` reads the keys (and the console's ANSI mode is switched on); elsewhere the terminal's `cbreak`
mode. If the keys cannot be read (not a terminal), the caller prints the help — the agent and CI never get
the menu (`ALESPEC_NO_MENU=1` switches it off).
"""

import json
import os
import shutil
import sys
from pathlib import Path

import alespec_cli as cli

# The menu speaks English only (a short description next to every command), whatever the project's language.
TEXT = {
    'agent': "the default agent",
    'agent_set': "choose another agent",
    'agent_show': "which agent is default",
    'check_all': "every instance",
    'code_bad': "invalid code — ./alespec doctor",
    'disabled': "disabled",
    'doctor': "check the installation",
    'export_doc': "PDF from the documents",
    'gate': "why a phase won't start",
    'help': "help: commands, skills",
    'group_all': "all {n} together",
    'group_row': "{code} · group of {n}: {names}",
    'again': "— Enter: back to the menu · q: quit —",
    'hint': "↑/↓ move · Enter: select · ←/Esc: back · q: quit",
    'no_codes': "No plugin code installed — from the framework repository: ./install-plugin.sh <code> --path <project>",
    'no_instances': "No plugin instance yet — first: {entry} plugin setup",
    'no_items': "Nothing to choose.",
    'plugin': "manage plugins",
    'plugin_check': "check an instance",
    'plugin_unset': "take an instance off (the code stays)",
    'plugin_disable': "disable",
    'plugin_enable': "enable",
    'plugin_list': "the tree of instances",
    'plugin_info': "a plugin's card: description, anchors, parameters",
    'info_instances': "{n} instance(s)",
    'info_no_instance': "no instance yet",
    'plugin_rename': "rename",
    'plugin_setup': "new instance",
    'plugin_update': "settings of an instance",
    'rename_ask': "The new name ({name}; empty: back): ",
    'run': "→ {cmd}",
    'secrets': "secrets: list, enter",
    'secrets_list': "secret names and state",
    'secrets_set': "enter the secrets",
    'status': "state of the cycles",
    'status_all': "every cycle",
    'test': "run tests",
    'test_local': "locally",
    'test_remote': "on the remote environment",
    'tls': "local TLS certificates",
    'version': "installed version",
}

BACK, QUIT = object(), object()
HIDDEN = {"setup-engine"}
TOP_ORDER = ("plugin", "secrets", "doctor", "status", "gate", "test", "agent", "version", "export-doc", "tls", "help")
INSTANCE_SUBS = ("update", "check", "enable", "disable", "rename", "unset")

SEL = "\x1b[1;30;46m"      # the selected row: bold black on cyan
DIM = "\x1b[2m"
BOLD = "\x1b[1m"
RESET = "\x1b[0m"


# ── the keys ───────────────────────────────────────────────────────────────────

class Keys:
    """A key reader: `read()` → 'up' | 'down' | 'left' | 'right' | 'home' | 'end' | 'enter' |
    'esc' | 'back' | a character. The `with` block puts the terminal into raw mode, and restores it."""

    def __enter__(self):
        if os.name == "nt":
            import msvcrt          # noqa: F401 — Windowson ez olvas
            _windows_vt()
            self.old = None
        else:
            import termios
            import tty
            self.fd = sys.stdin.fileno()
            self.old = termios.tcgetattr(self.fd)
            tty.setcbreak(self.fd)
        sys.stdout.write("\x1b[?25l")          # a kurzor elrejtve
        sys.stdout.flush()
        return self

    def __exit__(self, *exc):
        sys.stdout.write("\x1b[?25h" + RESET)
        sys.stdout.flush()
        if self.old is not None:
            import termios
            termios.tcsetattr(self.fd, termios.TCSADRAIN, self.old)
        return False

    def read(self):
        if os.name == "nt":
            import msvcrt
            ch = msvcrt.getwch()
            if ch in ("\x00", "\xe0"):
                return {"H": "up", "P": "down", "K": "left", "M": "right", "G": "home", "O": "end"}.get(
                    msvcrt.getwch(), "")
            if ch == "\x03":
                raise KeyboardInterrupt
            return self._plain(ch)
        import select
        ch = os.read(self.fd, 1).decode("utf-8", "replace")
        if ch == "\x1b":
            seq = ""
            while select.select([self.fd], [], [], 0.05)[0] and len(seq) < 5:
                seq += os.read(self.fd, 1).decode("utf-8", "replace")
                if seq[-1].isalpha() or seq[-1] == "~":
                    break
            if not seq:
                return "esc"
            return {"[A": "up", "OA": "up", "[B": "down", "OB": "down", "[C": "right", "OC": "right",
                    "[D": "left", "OD": "left", "[H": "home", "OH": "home", "[1~": "home",
                    "[F": "end", "OF": "end", "[4~": "end"}.get(seq, "")
        return self._plain(ch)

    @staticmethod
    def _plain(ch):
        if ch in ("\r", "\n"):
            return "enter"
        if ch == "\x1b":
            return "esc"
        if ch in ("\x7f", "\x08"):
            return "back"
        return ch


def _windows_vt():
    """The ANSI mode of the Windows console (the colours and the cursor moves)."""
    try:
        import ctypes
        k = ctypes.windll.kernel32
        h = k.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        if k.GetConsoleMode(h, ctypes.byref(mode)):
            k.SetConsoleMode(h, mode.value | 0x0004)
    except Exception:
        pass


def available():
    """Whether the menu may ask: a terminal on both sides, not switched off, and the keys are readable."""
    if os.environ.get("ALESPEC_NO_MENU") or os.environ.get("CI") or os.environ.get("AS_CI_RUN"):
        return False
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        return False
    try:
        if os.name == "nt":
            import msvcrt  # noqa: F401
        else:
            import termios
            termios.tcgetattr(sys.stdin.fileno())
    except Exception:
        return False
    return True


# ── one chooser ────────────────────────────────────────────────────────────────

def _fit(text, width):
    return text if len(text) <= width else text[:max(0, width - 1)] + "…"


def choose(keys, path, items, pos=0, note=None):
    """One level: `items` = [(value, label, description)]. → the selected value, `BACK` or `QUIT`."""
    if not items:
        items = []
    pos = min(max(pos, 0), max(len(items) - 1, 0))
    drawn = 0
    top = 0
    while True:
        cols, rows = shutil.get_terminal_size((100, 30))
        view = max(3, min(len(items), rows - 6)) if items else 0
        if pos < top:
            top = pos
        elif pos >= top + view:
            top = pos - view + 1
        width = max((len(lbl) for _, lbl, _ in items), default=0)
        lines = [f"{BOLD}{_fit(' › '.join(path), cols - 1)}{RESET}"]
        if note:
            lines.append(_fit(note, cols - 1))
        lines.append("")
        if top > 0:
            lines.append(f"{DIM}   ↑ …{RESET}")
        for i in range(top, min(top + view, len(items))):
            _val, lbl, desc = items[i]
            text = _fit(f"{lbl.ljust(width)}   {desc}", cols - 6)
            if i == pos:
                lines.append(f" ❯ {SEL} {text} {RESET}")
            else:
                head, _, rest = text.partition("   ")
                lines.append(f"    {head}   {DIM}{rest}{RESET}" if rest else f"    {head}")
        if top + view < len(items):
            lines.append(f"{DIM}   ↓ …{RESET}")
        lines.append("")
        lines.append(f"{DIM}{_fit(_t('hint'), cols - 1)}{RESET}")
        out = (f"\x1b[{drawn}A\r\x1b[J" if drawn else "") + "\n".join(lines) + "\n"
        sys.stdout.write(out)
        sys.stdout.flush()
        drawn = len(lines)
        key = keys.read()
        if key == "up" and items:
            pos = (pos - 1) % len(items)
        elif key == "down" and items:
            pos = (pos + 1) % len(items)
        elif key == "home":
            pos = 0
        elif key == "end" and items:
            pos = len(items) - 1
        elif key in ("enter", "right") and items:
            sys.stdout.write(f"\x1b[{drawn}A\r\x1b[J")
            sys.stdout.flush()
            return items[pos][0]
        elif key in ("left", "esc", "back"):
            sys.stdout.write(f"\x1b[{drawn}A\r\x1b[J")
            sys.stdout.flush()
            return BACK
        elif key in ("q", "Q"):
            sys.stdout.write(f"\x1b[{drawn}A\r\x1b[J")
            sys.stdout.flush()
            return QUIT


# ── the sources of the choices ─────────────────────────────────────────────────

def _desc(key, fallback=""):
    return TEXT.get(key[4:] if key.startswith("mnu_") else key, fallback)


def _t(key, **kw):
    """A menu text from `TEXT` (English only — not the project-language table)."""
    return TEXT.get(key, key).format(**kw)


def top_items():
    names = [n for n in TOP_ORDER if n in cli.COMMANDS]
    names += sorted(n for n in cli.COMMANDS if n not in names and n not in HIDDEN)
    return [(n, n, _desc(f"mnu_{n.replace('-', '_')}")) for n in names]


def _code_items(code_root=None):
    """The installed plugin codes (of the chosen agent), read anew every time (a newly installed one shows up on
    the next run): the name with its type in brackets, and the code's own `summary` from its `plugin.json`."""
    import plugin_loader as pl
    items = []
    for name, code in sorted(pl.installed_codes(code_root).items()):
        if isinstance(code, Exception):
            items.append((name, f"{name} (?)", _t("code_bad")))
            continue
        items.append((name, f"{name} ({code.type})", code.summary))
    return items


GROUP = "@group:"


def _with_type(code, code_root=None):
    """`jira (command)` — the code with its type, from the chosen agent's installed code (`?` when it is not
    installed there)."""
    import plugin_loader as pl
    c = pl.installed_codes(code_root).get(code)
    return f"{code} ({c.type if c is not None and not isinstance(c, Exception) else '?'})"


def _instance_row(d, code_root=None):
    try:
        cfg = json.loads((d / "config.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        cfg = {}
    code = cfg.get("plugin", "?") if isinstance(cfg, dict) else "?"
    off = isinstance(cfg, dict) and cfg.get("enabled", True) is False
    return (d.name, d.name, _with_type(code, code_root) + (f" · {_t('disabled')}" if off else ""))


def _instance_items(root, code_root=None):
    """The instances (`.alespec-plugins/instance/`); the members of a group (`groups.json`) as one row, in the
    place of its first member."""
    import plugin_loader as pl
    base = pl.instances_dir(root)
    folders = [d for d in sorted(base.iterdir()) if d.is_dir()] if base.is_dir() else []
    names = {d.name for d in folders}
    groups = {}
    for g in pl.read_groups(root):
        members = [n for n in g["instances"] if n in names]
        if len(members) > 1:
            for n in members:
                groups.setdefault(n, (g, members))
    items, shown = [], set()
    for d in folders:
        if d.name in groups:
            g, members = groups[d.name]
            if g["id"] not in shown:
                shown.add(g["id"])
                items.append((GROUP + g["id"], g["id"],
                              _t("group_row", code=_with_type(g.get("code") or "?", code_root), n=len(members),
                                 names=", ".join(members))))
            continue
        items.append(_instance_row(d, code_root))
    return items


def _group_items(root, gid, with_all=True, code_root=None):
    """A group's level: first all members together (`--group`), then the members one by one."""
    import plugin_loader as pl
    base = pl.instances_dir(root)
    g = next((x for x in pl.read_groups(root) if x["id"] == gid), None)
    members = [n for n in (g or {}).get("instances", []) if (base / n).is_dir()]
    items = [("--group", _t("group_all", n=len(members)), ", ".join(members))] if with_all and members else []
    return items + [_instance_row(base / n, code_root) for n in members], members


# ── the levels of the commands ─────────────────────────────────────────────────

PLUGIN_SUBS = ("list", "info", "setup", "update", "check", "enable", "disable", "rename", "unset")
SUBMENUS = ("plugin", "secrets", "agent", "test", "gate", "status")


INFO_BACK = []          # the code whose card was shown last: the menu comes back to the code list, on it


def _info_items(code_root=None, root=None):
    """The installed codes for `plugin info`: ✔ and the count when the code has instances in the project
    (· when it has none), the name with its type and version, the summary."""
    import plugin_loader as pl
    count = {}
    try:
        for i in pl.instances(root):
            count[i.code_name] = count.get(i.code_name, 0) + 1
    except Exception:           # a broken instance must not hide the codes
        pass
    items = []
    for name, code in sorted(pl.installed_codes(code_root).items()):
        if isinstance(code, Exception):
            items.append((name, f"✗ {name} (?)", _t("code_bad")))
            continue
        k = count.get(name, 0)
        mark = f"✔ {k}" if k else "·  "
        items.append((name, f"{mark} {name} ({code.type} {code.version})",
                      code.summary + (f" — {_t('info_instances', n=k)}" if k else f" — {_t('info_no_instance')}")))
    return items


def _plugin(keys, path, root, pos=None):
    subs = PLUGIN_SUBS
    pos = pos or 0
    while True:
        code_root = None                    # the project's `.alespec-plugins/src/`, shared by every agent
        items = [(s, s, _desc(f"mnu_plugin_{s}")) for s in subs]
        if INFO_BACK and subs[pos] == "info":
            sub = "info"                    # back from a card: straight to the code list
        else:
            sub = choose(keys, path + ["plugin"], items, pos)
        if sub in (QUIT, BACK):
            return sub
        pos = subs.index(sub)
        here = path + ["plugin", sub]
        tail = []
        if sub == "list":
            return ["plugin", "list"] + tail
        if sub == "info":
            items = _info_items(code_root, root)
            names = [v for v, _, _ in items]
            last = INFO_BACK.pop() if INFO_BACK else None
            got = choose(keys, here, items, names.index(last) if last in names else 0,
                         note=None if items else _t("no_codes"))
            if got is QUIT:
                return QUIT
            if got is BACK:
                continue
            INFO_BACK.append(got)
            return ["plugin", "info", got]
        if sub == "setup":
            items = _code_items(code_root)
            note = None if items else _t("no_codes")
            got = choose(keys, here, items, note=note)
        else:
            items = _instance_items(root, code_root)
            if sub == "check" and items:
                items = [("--all", "--all", _desc("mnu_check_all"))] + items
            note = None if items else _t("no_instances", entry=cli.entry())
            got = choose(keys, here, items, note=note)
        if got is QUIT:
            return QUIT
        if got is BACK:
            continue
        if isinstance(got, str) and got.startswith(GROUP):
            gid = got[len(GROUP):]
            items, members = _group_items(root, gid, with_all=sub != "rename", code_root=code_root)
            picked = choose(keys, here + [gid], items)
            if picked is QUIT:
                return QUIT
            if picked is BACK or not members:
                continue
            if picked == "--group":
                return ["plugin", sub, members[0], "--group"] + tail
            if sub in ("update", "unset"):
                return ["plugin", sub, picked, "--no-group"] + tail
            got = picked
        if sub == "rename":
            new = _ask(_t("rename_ask", name=got))
            if not new:
                continue
            return ["plugin", "rename", got, new] + tail
        return ["plugin", sub, got] + tail


def _ask(prompt):
    sys.stdout.write("\x1b[?25h")
    sys.stdout.flush()
    try:
        import termios
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        new = termios.tcgetattr(fd)
        new[3] |= termios.ICANON | termios.ECHO
        termios.tcsetattr(fd, termios.TCSADRAIN, new)
        try:
            return input(prompt).strip()
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)
    except (ImportError, OSError):
        return input(prompt).strip()
    except EOFError:
        return ""
    finally:
        sys.stdout.write("\x1b[?25l")
        sys.stdout.flush()


def _two_level(keys, path, name, first, second=None):
    """The first choice of a command (`first`: [(value, label, description)]), and the second if needed."""
    pos = 0
    while True:
        note = None if first else _t("no_items")
        got = choose(keys, path + [name], first, pos, note=note)
        if got in (BACK, QUIT):
            return got
        pos = [v for v, _, _ in first].index(got)
        if second is None:
            return got if isinstance(got, list) else [name, *([got] if got else [])]
        items = second(got)
        if items is None:
            return [name, got]
        nxt = choose(keys, path + [name, got], items)
        if nxt is QUIT:
            return QUIT
        if nxt is BACK:
            continue
        return [name, got, nxt]


def _sub_menu(keys, path, name, root, pos=None):
    if name == "plugin":
        return _plugin(keys, path, root, pos)
    pos = pos or 0
    if name == "secrets":
        return _two_level(keys, path, name, [
            ("", "list", _desc("mnu_secrets_list")),
            ("set", "set", _desc("mnu_secrets_set"))])
    if name == "agent":
        import agent_call
        plats = [(n, n, "") for n, _ in agent_call.installed(root)]
        return _two_level(keys, path, name, [
            ("show", "show", _desc("mnu_agent_show")),
            ("set", "set", _desc("mnu_agent_set"))],
            lambda v: plats if v == "set" else None)
    if name == "test":
        from alespec_doctor import declared_categories
        cats = [(c, c, "") for c in declared_categories(Path(root))]
        envs = [("local", "local", _desc("mnu_test_local")), ("remote", "remote", _desc("mnu_test_remote"))]
        return _two_level(keys, path, name, cats, lambda v: envs)
    if name == "gate":
        skills = [(n[3:] if n.startswith("as-") else n, n, d[:60]) for n, d in cli.installed_skills(root)]
        got = _two_level(keys, path, name, skills)
        return got if got in (BACK, QUIT) else ["gate", "--skill", got[-1]]
    if name == "status":
        specs = Path(root) / "specs"
        cycles = sorted(p.name for p in specs.iterdir() if p.is_dir() and p.name.startswith("cycle-")) \
            if specs.is_dir() else []
        return _two_level(keys, path, name, [("", "all", _desc("mnu_status_all"))] + [(c, c, "") for c in cycles])
    return [name]


# ── the menu ───────────────────────────────────────────────────────────────────

def _pick(keys, path, root, resume):
    """One walk through the menu: the chosen command's arguments, or None on quit. `resume` = (the top
    command, the position on its own level) — after a command the menu comes back where it was started."""
    items = top_items()
    names = [v for v, _, _ in items]
    pos = 0
    while True:
        if resume and resume[0] in names:
            name, sub_pos = resume
            resume = None
            pos = names.index(name)
            if name not in SUBMENUS:
                name = choose(keys, path, items, pos)
                sub_pos = None
        else:
            name = choose(keys, path, items, pos)
            sub_pos = None          # entered anew (not back from a command)
        if name in (BACK, QUIT):
            return None
        pos = names.index(name)
        got = _sub_menu(keys, path, name, root, sub_pos)
        if got is QUIT:
            return None
        if got is BACK:
            continue
        return [a for a in got if a != ""]


def _again(keys):
    """After a command: Enter (or →) back to the menu; q / Esc / ← quits."""
    print()
    print(f"{DIM}{_t('again')}{RESET}")
    while True:
        key = keys.read()
        if key in ("enter", "right"):
            return True
        if key in ("q", "Q", "esc", "left", "back"):
            return False


def run():
    """The menu: after the chosen command it comes back to the level where the command was chosen (Enter), or
    quits (q). → the exit code of the last command (0 if none ran)."""
    root = cli.project_root()
    path = [cli.entry()]
    resume, rc = None, 0
    try:
        while True:
            with Keys() as keys:
                argv = _pick(keys, path, root, resume)
            if argv is None:
                return rc
            print(_t("run", cmd=f"{cli.entry()} {' '.join(argv)}"))
            print()
            os.environ.pop(cli.CHOSEN_ENV, None)     # the agent of the previous command does not carry over
            try:
                rc = cli.COMMANDS[argv[0]][0](argv[1:]) or 0
            except SystemExit as e:
                rc = e.code if isinstance(e.code, int) else 1
            except KeyboardInterrupt:
                print()
                rc = 130
            sub = argv[1] if len(argv) > 1 else ""
            resume = (argv[0], PLUGIN_SUBS.index(sub) if argv[0] == "plugin" and sub in PLUGIN_SUBS else 0)
            with Keys() as keys:
                if not _again(keys):
                    return rc
    except KeyboardInterrupt:
        print()
        return 130
