"""T1′ — az `install.ps1` ágai (Pester, `podman`-konténerben), és az egyezésvizsgálat.

A `pwsh` MINDIG a `tests/Containerfile` képéből fut (akkor is, ha a gépen van helyi
`pwsh`), így a futás gépenként azonos. `podman` vagy a kép nélkül az eset `fail`, a kiírt
teendővel — a T1′ sosem `skip`.

- `T1p/pester/<T1-NNN>` — a `tests/pester/install.Tests.ps1` esetei, egyenként;
- `T1p/equal` — a mátrix minden kombinációja `install.ps1`-gyel (a konténerben) és
  `install.sh`-val (a gépen): a két fa bájtra azonos (a forrás refje és a `__pycache__`
  nélkül).
"""

import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import threading
from pathlib import Path

from . import layout, matrix, t0
from .cases import Case, Result
from .config import ROOT, TESTS

CONTAINERFILE = TESTS / "Containerfile"
PESTER_FILE = TESTS / "pester" / "install.Tests.ps1"
_CASE = re.compile(r"^\s*# @case (T1-\d{3})(.*)$", re.MULTILINE)
_ATTR = re.compile(r'(\w+)=("[^"]*"|\S+)')
_build_lock = threading.Lock()
_built = {}


def image_tag():
    digest = hashlib.sha256(CONTAINERFILE.read_bytes()).hexdigest()[:12]
    return f"localhost/alespec-pwsh:{digest}"


def ensure_image(ctx):
    """A kép megléte (építés egyszer, futásonként); hiba esetén a teendő szövege."""
    if not shutil.which("podman"):
        return ("a `podman` nem érhető el — telepítsd (pl. `sudo dnf install podman`); a T1′ "
                "a `pwsh`-t mindig konténerből futtatja")
    tag = image_tag()
    with _build_lock:
        if tag in _built:
            return _built[tag]
        r = subprocess.run(["podman", "image", "exists", tag], capture_output=True)
        if r.returncode != 0:
            ctx.log(f"[a kép építése: {tag}]")
            b = subprocess.run(["podman", "build", "-q", "-t", tag, "-f", str(CONTAINERFILE), str(TESTS)],
                               capture_output=True, text=True, timeout=900)
            ctx.log(b.stdout[-2000:] + b.stderr[-4000:])
            if b.returncode != 0:
                _built[tag] = (f"a `{tag}` kép nem épült fel (rc={b.returncode}) — nézd meg a naplót; "
                               f"a hivatalos PowerShell-kép és a PSGallery hálózati elérést kér")
                return _built[tag]
        _built[tag] = None
        return None


def parse_annotations():
    out = {}
    for m in _CASE.finditer(PESTER_FILE.read_text(encoding="utf-8")):
        attrs = {"switches": set(), "errors": set(), "platforms": set(), "ci": set()}
        for key, raw in _ATTR.findall(m.group(2)):
            raw = raw.strip('"')
            if key == "errors":
                attrs["errors"] |= {x for x in raw.split("|") if x}
            elif key in attrs:
                attrs[key] |= {x for x in raw.split(",") if x}
        out[m.group(1)] = attrs
    return out


def catalog():
    ann = parse_annotations()
    cat = {"switches": set(), "errors": set(), "platforms": set(), "ci_agents": set(), "cases": set(ann)}
    for a in ann.values():
        cat["switches"] |= a["switches"]
        cat["errors"] |= a["errors"]
        cat["platforms"] |= a["platforms"]
        cat["ci_agents"] |= a["ci"]
    return cat


def _podman_run(ctx, args, volumes, timeout=None):
    # `label=disable`: a forrást nem címkézzük át (a `:Z` a fejlesztő repóját írná át, és
    # a párhuzamos konténerek egymás elől zárnák el)
    argv = ["podman", "run", "--rm", "--network=none", "--security-opt", "label=disable"]
    for host, guest, mode in volumes:
        argv += ["-v", f"{host}:{guest}:{mode}"]
    argv += [image_tag()] + args
    return ctx.run(argv, stdin_devnull=True, timeout=timeout)


def _pester_case(case_id):
    def run(ctx):
        err = ensure_image(ctx)
        if err:
            return Result("fail", err)
        script = ("$c = New-PesterConfiguration; "
                  "$c.Run.Path = '/repo/tests/pester/install.Tests.ps1'; "
                  f"$c.Filter.FullName = '*{case_id} *'; "
                  "$c.Output.Verbosity = 'Detailed'; $c.Run.PassThru = $true; "
                  "$r = Invoke-Pester -Configuration $c; "
                  "if ($r.PassedCount -ge 1 -and $r.FailedCount -eq 0) { exit 0 } else { exit 1 }")
        r = _podman_run(ctx, ["pwsh", "-NoProfile", "-Command", script], [(ROOT, "/repo", "ro")])
        if r.returncode == 0:
            return Result("pass")
        plain = re.sub(r"\x1b\[[0-9;]*m", "", r.stdout + r.stderr)
        lines = [l.strip() for l in plain.splitlines() if l.strip().startswith(("[-]", "Expected", "at "))]
        return Result("fail", " | ".join(lines[:3])[:300] or f"rc={r.returncode}")
    return run


def _equal_case(combos):
    def run(ctx):
        err = ensure_image(ctx)
        if err:
            return Result("fail", err)
        out = ctx.workdir / "ps"
        out.mkdir()
        spec = [{"key": c.key, "args": _ps_args(c)} for c in combos]
        (out / "combos.json").write_text(json.dumps(spec), encoding="utf-8")
        script = (
            "$spec = Get-Content /out/combos.json -Raw | ConvertFrom-Json; "
            "$spec | ForEach-Object -ThrottleLimit 8 -Parallel { "
            "  $d = Join-Path '/out' ($_.key -replace '/', '__'); New-Item -ItemType Directory $d | Out-Null; "
            "  $a = @($_.args) + @('-Path', $d); "
            "  & pwsh -NoProfile -File /repo/install.ps1 @a *> (Join-Path '/out' (($_.key -replace '/', '__') + '.log')); "
            "  Set-Content -Path (Join-Path '/out' (($_.key -replace '/', '__') + '.rc')) -Value $LASTEXITCODE "
            "}")
        r = _podman_run(ctx, ["pwsh", "-NoProfile", "-Command", script],
                        [(ROOT, "/repo", "ro"), (out, "/out", "rw")], timeout=560)
        if r.returncode != 0:
            return Result("fail", f"a konténeres telepítés bukott (rc={r.returncode})")
        problems = []
        for c in combos:
            name = c.key.replace("/", "__")
            rc_file = out / f"{name}.rc"
            rc = rc_file.read_text().strip() if rc_file.is_file() else "?"
            if rc != "0":
                problems.append(f"{c.key}: az install.ps1 rc={rc}")
                continue
            sh_dest = ctx.workdir / "sh" / name
            sh_dest.mkdir(parents=True)
            res = layout.install(c, sh_dest)
            if res.returncode != 0:
                problems.append(f"{c.key}: az install.sh rc={res.returncode}")
                continue
            a, b = t0.tree_hashes(sh_dest), t0.tree_hashes(out / name)
            diff = sorted(p for p in set(a) | set(b) if a.get(p) != b.get(p))
            if diff:
                problems.append(f"{c.key}: {len(diff)} fájl eltér — {', '.join(diff[:5])}")
        for p in problems:
            ctx.log("✗ " + p)
        if problems:
            return Result("fail", f"{len(problems)} kombinációban eltér a két telepítő fája — {problems[0]}")
        return Result("pass", "", {"combos": len(combos)})
    return run


def _ps_args(c):
    args = ["-Platform", c.platform, "-PromptLang", c.prompt_lang, "-ProjectLang", c.project_lang,
            "-Force", "-SddMode", c.sdd_mode]
    if c.ci_agent:
        args += ["-CiAgent", c.ci_agent]
        if c.ci_agent == "command":
            args += ["-CiAgentCommand", matrix.COMMAND_TEMPLATE]
    return args


def cases(scope, selection):
    out = []
    for case_id in sorted(parse_annotations()):
        out.append(Case(id=f"T1p/pester/{case_id}", layer="T1p", run=_pester_case(case_id)))
    out.append(Case(id="T1p/equal", layer="T1p", run=_equal_case(selection.combos()), timeout=600))
    return out
