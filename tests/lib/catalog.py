"""The machine check of completeness: every platform, CI agent, installer switch and installer
error message has a T1/T1′ case, every script that takes over a mechanical step has a T0 case.
There is no exemption list. The skills' behaviour is measured by the end-to-end run (`E2E`), their
loading by T0."""

import re

from . import matrix
from .cases import layer_module
from .config import ROOT

_SH_OPT = re.compile(r"^\s+(--[a-z][a-z-]*)\)", re.MULTILINE)
_SH_ERR = re.compile(r'error\s+"([^"]+)"')
_PS_PARAM = re.compile(r"^\s*\[(?:string|switch)\]\s*\$([A-Za-z]+)", re.MULTILINE)
_PS_ERR = re.compile(r'Write-Err(?:or)?\s+"([^"]+)"')


def installer_switches():
    """The switches of `install.sh` (the branches of `parse_args`) and the parameters of `install.ps1`."""
    sh = (ROOT / "install.sh").read_text(encoding="utf-8")
    body = sh[sh.index("parse_args() {"):sh.index("\n}\n", sh.index("parse_args() {"))]
    opts = set(_SH_OPT.findall(body)) | {"-h"}
    ps = (ROOT / "install.ps1").read_text(encoding="utf-8")
    params = set(_PS_PARAM.findall(ps[:ps.find("function ")] if "function " in ps else ps))
    return opts, params


def plugin_installer_switches():
    """The switches of `install-plugin.sh` (the branches of `parse_args`, without `-h` and the
    `--from=…` form: that one sits on the `--from` branch) and the parameters of `install-plugin.ps1`."""
    sh = (ROOT / "install-plugin.sh").read_text(encoding="utf-8")
    body = sh[sh.index("parse_args() {"):sh.index("\n}\n", sh.index("parse_args() {"))]
    opts = set(re.findall(r"^\s+(--[a-z][a-z-]*)(?:\||\))", body, re.MULTILINE)) | {"-h"}
    ps = (ROOT / "install-plugin.ps1").read_text(encoding="utf-8-sig")
    head = ps[:ps.find("function ")] if "function " in ps else ps
    params = set(re.findall(r"^\s*\[(?:string|switch|string\[\])\]\s*\$([A-Za-z]+)", head, re.MULTILINE))
    return opts, params


def plugin_installer_errors():
    """The `error "…"` messages of `install-plugin.sh` and the `Write-Err "…"` messages of
    `install-plugin.ps1` (their constant beginning)."""
    def stem(msg):
        return re.split(r"\$\{|\$[A-Za-z(]|'\$", msg)[0].strip()
    sh = (ROOT / "install-plugin.sh").read_text(encoding="utf-8")
    ps = (ROOT / "install-plugin.ps1").read_text(encoding="utf-8-sig")
    return ({stem(m) for m in _SH_ERR.findall(sh) if stem(m)},
            {stem(m) for m in _PS_ERR.findall(ps) if stem(m)})


def installer_errors():
    """The `error "…"` messages of `install.sh` and the error messages of `install.ps1`, without
    the variable parts (a case matches the constant beginning of the text)."""
    def stem(msg):
        return re.split(r"\$\{|\$[A-Za-z(]|'\$", msg)[0].strip()
    sh = (ROOT / "install.sh").read_text(encoding="utf-8")
    ps = (ROOT / "install.ps1").read_text(encoding="utf-8")
    # the prerequisite lines of the install helper (`--check-prereqs`): both installers print them
    helper = (ROOT / "prompts" / "scripts" / "install-helper.py").read_text(encoding="utf-8")
    m = re.search(r"^PREREQ_MESSAGES = \(([^)]*)\)", helper, re.MULTILINE)
    prereq = set(re.findall(r'"([^"]+)"', m.group(1))) if m else set()
    return ({stem(m) for m in _SH_ERR.findall(sh) if stem(m)} | prereq,
            {stem(m) for m in _PS_ERR.findall(ps) if stem(m)} | prereq)


def _covers(annotated, message):
    """Does the text named in the case cover the installer's error message (the case names the
    constant beginning of the text — or the other way round, if the message itself is shorter)."""
    return message.startswith(annotated) or annotated.startswith(message) or annotated in message


def _catalog(layer):
    mod = layer_module(layer)
    if mod is None or not hasattr(mod, "catalog"):
        return None
    return mod.catalog()


def completeness_problems():
    problems = []
    t1, t1p = (_catalog(x) for x in ("T1", "T1p"))
    for name, cat in (("T1", t1), ("T1′", t1p)):
        if cat is None:
            problems.append(f"the {name} layer is not implemented yet (no `catalog()`)")
    opts, params = installer_switches()
    errs_sh, errs_ps = installer_errors()
    if t1 is not None:
        for o in sorted(opts - t1.get("switches", set())):
            problems.append(f"T1: the `install.sh {o}` switch has no case")
        for e in sorted(errs_sh):
            if not any(_covers(m, e) for m in t1.get("errors", set())):
                problems.append(f"T1: the `install.sh` error message has no case: {e!r}")
        for p in sorted(set(matrix.platforms()) - t1.get("platforms", set())):
            problems.append(f"T1: the `{p}` platform has no case")
        for c in sorted(set(matrix.ci_agents()) - t1.get("ci_agents", set())):
            problems.append(f"T1: the `{c}` CI agent has no case")
    if t1p is not None:
        for p in sorted(params - t1p.get("switches", set())):
            problems.append(f"T1′: the `install.ps1 -{p}` parameter has no case")
        for e in sorted(errs_ps):
            if not any(_covers(m, e) for m in t1p.get("errors", set())):
                problems.append(f"T1′: the `install.ps1` error message has no case: {e!r}")
    # `install-plugin.sh` / `.ps1` (the plugin installer) the same way, with its own cases.
    p_opts, p_params = plugin_installer_switches()
    p_errs_sh, p_errs_ps = plugin_installer_errors()
    if t1 is not None:
        for o in sorted(p_opts - t1.get("plugin_switches", set())):
            problems.append(f"T1: the `install-plugin.sh {o}` switch has no case")
        for e in sorted(p_errs_sh):
            if not any(_covers(m, e) for m in t1.get("plugin_errors", set())):
                problems.append(f"T1: the `install-plugin.sh` error message has no case: {e!r}")
    if t1p is not None:
        for p in sorted(p_params - t1p.get("plugin_switches", set())):
            problems.append(f"T1′: the `install-plugin.ps1 -{p}` parameter has no case")
        for e in sorted(p_errs_ps):
            if not any(_covers(m, e) for m in t1p.get("plugin_errors", set())):
                problems.append(f"T1′: the `install-plugin.ps1` error message has no case: {e!r}")
    # The branches of the framework's scripts (T0/scripts): every script that takes over a mechanical step has a case.
    from . import t0scripts
    covered = {name.split("/", 1)[0] for name, _ in t0scripts.CASES}
    for script in t0scripts.REQUIRED_SCRIPT_CASES:
        if script not in covered:
            problems.append(f"T0/scripts: the `{script}.py` script has no case")
    return problems
