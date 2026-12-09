"""A teljesség gépi ellenőrzése: minden platformnak, CI-ágensnek, telepítő-kapcsolónak és
telepítő-hibaüzenetnek van T1/T1′-esete, a gépies lépéseket átvevő scripteknek T0-esete.
Felmentő lista nincs. A skillek viselkedését a végigfutás (`E2E`) méri, a betöltésüket a T0."""

import re

from . import matrix
from .cases import layer_module
from .config import ROOT

_SH_OPT = re.compile(r"^\s+(--[a-z][a-z-]*)\)", re.MULTILINE)
_SH_ERR = re.compile(r'error\s+"([^"]+)"')
_PS_PARAM = re.compile(r"^\s*\[(?:string|switch)\]\s*\$([A-Za-z]+)", re.MULTILINE)
_PS_ERR = re.compile(r'Write-Err(?:or)?\s+"([^"]+)"')


def installer_switches():
    """Az `install.sh` kapcsolói (a `parse_args` ágai) és az `install.ps1` paraméterei."""
    sh = (ROOT / "install.sh").read_text(encoding="utf-8")
    body = sh[sh.index("parse_args() {"):sh.index("\n}\n", sh.index("parse_args() {"))]
    opts = set(_SH_OPT.findall(body)) | {"-h"}
    ps = (ROOT / "install.ps1").read_text(encoding="utf-8")
    params = set(_PS_PARAM.findall(ps[:ps.find("function ")] if "function " in ps else ps))
    return opts, params


def plugin_installer_switches():
    """Az `install-plugin.sh` kapcsolói (a `parse_args` ágai, az `-h` és a `--from=…` alak
    nélkül: az a `--from` ágán áll) és az `install-plugin.ps1` paraméterei."""
    sh = (ROOT / "install-plugin.sh").read_text(encoding="utf-8")
    body = sh[sh.index("parse_args() {"):sh.index("\n}\n", sh.index("parse_args() {"))]
    opts = set(re.findall(r"^\s+(--[a-z][a-z-]*)(?:\||\))", body, re.MULTILINE)) | {"-h"}
    ps = (ROOT / "install-plugin.ps1").read_text(encoding="utf-8-sig")
    head = ps[:ps.find("function ")] if "function " in ps else ps
    params = set(re.findall(r"^\s*\[(?:string|switch|string\[\])\]\s*\$([A-Za-z]+)", head, re.MULTILINE))
    return opts, params


def plugin_installer_errors():
    """Az `install-plugin.sh` `error "…"` és az `install-plugin.ps1` `Write-Err "…"` üzenetei
    (az állandó elejük)."""
    def stem(msg):
        return re.split(r"\$\{|\$[A-Za-z(]|'\$", msg)[0].strip()
    sh = (ROOT / "install-plugin.sh").read_text(encoding="utf-8")
    ps = (ROOT / "install-plugin.ps1").read_text(encoding="utf-8-sig")
    return ({stem(m) for m in _SH_ERR.findall(sh) if stem(m)},
            {stem(m) for m in _PS_ERR.findall(ps) if stem(m)})


def installer_errors():
    """Az `install.sh` `error "…"` üzenetei és az `install.ps1` hibaüzenetei, a változó
    részek nélkül (az eset a szöveg állandó elejére illeszt)."""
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
    """Az esetben megnevezett szöveg lefedi-e a telepítő hibaüzenetét (az eset a szöveg
    állandó elejét nevezi meg — vagy fordítva, ha az üzenet maga rövidebb)."""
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
            problems.append(f"a(z) {name} réteg még nincs megírva (nincs `catalog()`)")
    opts, params = installer_switches()
    errs_sh, errs_ps = installer_errors()
    if t1 is not None:
        for o in sorted(opts - t1.get("switches", set())):
            problems.append(f"T1: az `install.sh {o}` kapcsolónak nincs esete")
        for e in sorted(errs_sh):
            if not any(_covers(m, e) for m in t1.get("errors", set())):
                problems.append(f"T1: az `install.sh` hibaüzenetének nincs esete: {e!r}")
        for p in sorted(set(matrix.platforms()) - t1.get("platforms", set())):
            problems.append(f"T1: a(z) `{p}` platformnak nincs esete")
        for c in sorted(set(matrix.ci_agents()) - t1.get("ci_agents", set())):
            problems.append(f"T1: a(z) `{c}` CI-ágensnek nincs esete")
    if t1p is not None:
        for p in sorted(params - t1p.get("switches", set())):
            problems.append(f"T1′: az `install.ps1 -{p}` paraméternek nincs esete")
        for e in sorted(errs_ps):
            if not any(_covers(m, e) for m in t1p.get("errors", set())):
                problems.append(f"T1′: az `install.ps1` hibaüzenetének nincs esete: {e!r}")
    # Az `install-plugin.sh` / `.ps1` (a plugin-telepítő) ugyanígy, a saját eseteivel.
    p_opts, p_params = plugin_installer_switches()
    p_errs_sh, p_errs_ps = plugin_installer_errors()
    if t1 is not None:
        for o in sorted(p_opts - t1.get("plugin_switches", set())):
            problems.append(f"T1: az `install-plugin.sh {o}` kapcsolónak nincs esete")
        for e in sorted(p_errs_sh):
            if not any(_covers(m, e) for m in t1.get("plugin_errors", set())):
                problems.append(f"T1: az `install-plugin.sh` hibaüzenetének nincs esete: {e!r}")
    if t1p is not None:
        for p in sorted(p_params - t1p.get("plugin_switches", set())):
            problems.append(f"T1′: az `install-plugin.ps1 -{p}` paraméternek nincs esete")
        for e in sorted(p_errs_ps):
            if not any(_covers(m, e) for m in t1p.get("plugin_errors", set())):
                problems.append(f"T1′: az `install-plugin.ps1` hibaüzenetének nincs esete: {e!r}")
    # A keret scriptjeinek ágai (T0/scripts): a gépies lépéseket átvevő scripteknek mindnek van esete.
    from . import t0scripts
    covered = {name.split("/", 1)[0] for name, _ in t0scripts.CASES}
    for script in t0scripts.REQUIRED_SCRIPT_CASES:
        if script not in covered:
            problems.append(f"T0/scripts: a(z) `{script}.py` scriptnek nincs esete")
    return problems
