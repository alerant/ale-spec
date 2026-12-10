"""T1′ — the branches of `install.ps1` (Pester, in a `podman` container), and the equality check.

`pwsh` ALWAYS runs from the `tests/Containerfile` image (even if the machine has a local
`pwsh`), so the run is the same on every machine. Without `podman` or the image the case is
`fail`, with the action to take printed — T1′ is never `skip`.

- `T1p/pester/<T1-NNN>` — the cases of `tests/pester/install.Tests.ps1` and
  `install-plugin.Tests.ps1` (for `install-plugin.ps1`), one by one;
- `T1p/ps51-read` — the product's `.ps1` files, decoded the way Windows PowerShell 5.1 reads
  them (`shellcompat.ps51_text`), parse without error with the `pwsh` parser;
- `T1p/equal` — every combination of the matrix with `install.ps1` (in the container) and
  `install.sh` (on the host): the two trees are byte-identical (except the source ref and
  `__pycache__`).
"""

import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import threading
from pathlib import Path

from . import layout, matrix, shellcompat, t0
from .cases import Case, Result
from .config import ROOT, TESTS

CONTAINERFILE = TESTS / "Containerfile"
PESTER_FILE = TESTS / "pester" / "install.Tests.ps1"
# installer script → its Pester file (the case ID is that of the bats pair)
PESTER_FILES = {"install.ps1": PESTER_FILE,
                "install-plugin.ps1": TESTS / "pester" / "install-plugin.Tests.ps1"}
_CASE = re.compile(r"^\s*# @case (T1-\d{3})(.*)$", re.MULTILINE)
_ATTR = re.compile(r'(\w+)=("[^"]*"|\S+)')
_build_lock = threading.Lock()
_built = {}


def image_tag(containerfile=CONTAINERFILE, name="alespec-pwsh"):
    digest = hashlib.sha256(containerfile.read_bytes()).hexdigest()[:12]
    return f"localhost/{name}:{digest}"


def ensure_image(ctx, containerfile=CONTAINERFILE, name="alespec-pwsh"):
    """Ensure the image exists (built once per run); on error, the text of the action to take."""
    if not shutil.which("podman"):
        return ("`podman` is not available — install it (e.g. `sudo dnf install podman`); T1′ "
                "always runs `pwsh`, and T1 bash 3.2, from a container")
    tag = image_tag(containerfile, name)
    with _build_lock:
        if tag in _built:
            return _built[tag]
        r = subprocess.run(["podman", "image", "exists", tag], capture_output=True)
        if r.returncode != 0:
            ctx.log(f"[building the image: {tag}]")
            b = subprocess.run(["podman", "build", "-q", "-t", tag, "-f", str(containerfile), str(TESTS)],
                               capture_output=True, text=True, timeout=900)
            ctx.log(b.stdout[-2000:] + b.stderr[-4000:])
            if b.returncode != 0:
                _built[tag] = (f"the `{tag}` image failed to build (rc={b.returncode}) — check the log; "
                               f"building the image needs network access")
                return _built[tag]
        _built[tag] = None
        return None


def parse_annotations(path=PESTER_FILE):
    out = {}
    for m in _CASE.finditer(path.read_text(encoding="utf-8")):
        attrs = {"switches": set(), "errors": set(), "platforms": set(), "ci": set()}
        for key, raw in _ATTR.findall(m.group(2)):
            raw = raw.strip('"')
            if key == "errors":
                attrs["errors"] |= {x for x in raw.split("|") if x}
            elif key in attrs:
                attrs[key] |= {x for x in raw.split(",") if x}
        out[m.group(1)] = attrs
    return out


def case_files():
    """{case: its Pester file}."""
    out = {}
    for path in PESTER_FILES.values():
        for case_id in parse_annotations(path):
            out[case_id] = path
    return out


def catalog():
    """The coverage of `install.ps1` under the main keys; that of `install-plugin.ps1` under the
    `plugin_switches` / `plugin_errors` keys."""
    ann = parse_annotations()
    pann = parse_annotations(PESTER_FILES["install-plugin.ps1"])
    cat = {"switches": set(), "errors": set(), "platforms": set(), "ci_agents": set(),
           "cases": set(ann) | set(pann), "plugin_switches": set(), "plugin_errors": set()}
    for a in ann.values():
        cat["switches"] |= a["switches"]
        cat["errors"] |= a["errors"]
        cat["platforms"] |= a["platforms"]
        cat["ci_agents"] |= a["ci"]
    for a in pann.values():
        cat["plugin_switches"] |= a["switches"]
        cat["plugin_errors"] |= a["errors"]
    return cat


def _git_common_dir():
    """The worktree's common git dir (the main checkout's `.git`) if ROOT is a worktree; otherwise None."""
    dot = ROOT / ".git"
    if not dot.is_file():
        return None
    m = re.match(r"gitdir:\s*(.+)", dot.read_text(encoding="utf-8").strip())
    if not m:
        return None
    gitdir = Path(m.group(1))
    cd = gitdir / "commondir"
    common = (gitdir / cd.read_text(encoding="utf-8").strip()).resolve() if cd.is_file() else gitdir
    return common if common.is_dir() else None


def _podman_run(ctx, args, volumes, timeout=None):
    # `label=disable`: we do not relabel the source (`:Z` would rewrite the developer's repo,
    # and parallel containers would lock each other out)
    argv = ["podman", "run", "--rm", "--network=none", "--security-opt", "label=disable"]
    for host, guest, mode in volumes:
        argv += ["-v", f"{host}:{guest}:{mode}"]
    # run from a worktree, `.git` is only a pointer to the main checkout's `.git/worktrees/<name>`
    # dir: without the common git dir the container sees a source "without git", and
    # `install.ps1` writes `main` into the doc links instead of the commit (a false diff in `T1p/equal`)
    common = _git_common_dir()
    if common and any(Path(host) == ROOT for host, _, _ in volumes):
        argv += ["-v", f"{common}:{common}:ro"]
    argv += [image_tag()] + args
    return ctx.run(argv, stdin_devnull=True, timeout=timeout)


def _pester_case(case_id, path=PESTER_FILE):
    def run(ctx):
        err = ensure_image(ctx)
        if err:
            return Result("fail", err)
        script = ("$c = New-PesterConfiguration; "
                  f"$c.Run.Path = '/repo/tests/pester/{path.name}'; "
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
            return Result("fail", f"the container install failed (rc={r.returncode})")
        problems = []
        for c in combos:
            name = c.key.replace("/", "__")
            rc_file = out / f"{name}.rc"
            rc = rc_file.read_text().strip() if rc_file.is_file() else "?"
            if rc != "0":
                problems.append(f"{c.key}: install.ps1 rc={rc}")
                continue
            sh_dest = ctx.workdir / "sh" / name
            sh_dest.mkdir(parents=True)
            res = layout.install(c, sh_dest)
            if res.returncode != 0:
                problems.append(f"{c.key}: install.sh rc={res.returncode}")
                continue
            a, b = t0.tree_hashes(sh_dest), t0.tree_hashes(out / name)
            diff = sorted(p for p in set(a) | set(b) if a.get(p) != b.get(p))
            if diff:
                problems.append(f"{c.key}: {len(diff)} files differ — {', '.join(diff[:5])}")
        for p in problems:
            ctx.log("✗ " + p)
        if problems:
            return Result("fail", f"the two installers' trees differ in {len(problems)} combinations — {problems[0]}")
        return Result("pass", "", {"combos": len(combos)})
    return run


def _ps51_read_case(ctx):
    err = ensure_image(ctx)
    if err:
        return Result("fail", err)
    out = ctx.workdir / "ps51"
    out.mkdir()
    names = []
    for i, src in enumerate(shellcompat.product_ps1()):
        # the text 5.1 sees, written with a BOM: `pwsh` reads exactly the same characters
        name = f"{i:02d}-{src.name}"
        (out / name).write_bytes(shellcompat.BOM + shellcompat.ps51_text(src.read_bytes()).encode("utf-8"))
        names.append((name, src.relative_to(ROOT).as_posix()))
    script = ("$bad = 0; Get-ChildItem /out -Filter *.ps1 | ForEach-Object { "
              "$e = $null; [void][System.Management.Automation.Language.Parser]::ParseFile($_.FullName, [ref]$null, [ref]$e); "
              "foreach ($x in $e) { Write-Output (\"$($_.Name):$($x.Extent.StartLineNumber): $($x.Message)\"); $bad++ } }; "
              "if ($bad) { exit 1 } else { exit 0 }")
    r = _podman_run(ctx, ["pwsh", "-NoProfile", "-Command", script], [(out, "/out", "ro")])
    if r.returncode == 0:
        return Result("pass", "", {"files": [n for _, n in names]})
    lines = [l for l in r.stdout.splitlines() if l.strip()]
    for l in lines:
        ctx.log("✗ " + l)
    return Result("fail", f"{len(lines)} parse errors on the 5.1 read path — {lines[0] if lines else r.stderr[-200:]}"[:300])


def _ps_args(c):
    args = ["-Platform", c.platform, "-PromptLang", c.prompt_lang, "-ProjectLang", c.project_lang,
            "-Force", "-SddMode", c.sdd_mode]
    if c.ci_agent:
        args += ["-CiAgent", c.ci_agent]
        if c.ci_agent == "command":
            args += ["-CiAgentCommand", matrix.COMMAND_TEMPLATE]
    if c.training:
        args += ["-TrainingMode"]
    return args


def cases(selection):
    out = []
    files = case_files()
    for case_id in sorted(files):
        out.append(Case(id=f"T1p/pester/{case_id}", layer="T1p", run=_pester_case(case_id, files[case_id])))
    out.append(Case(id="T1p/ps51-read", layer="T1p", run=_ps51_read_case))
    # the training install too: the trees of `.ps1 -TrainingMode` and `.sh --training-mode` are byte-identical
    combos = list(selection.combos())
    keys = {c.key for c in combos}
    combos += [c for c in matrix.training_combos() if c.platform in {x.platform for x in combos}
               and (c.prompt_lang, c.project_lang) in {(x.prompt_lang, x.project_lang) for x in combos}
               and c.key not in keys]
    out.append(Case(id="T1p/equal", layer="T1p", run=_equal_case(combos), timeout=600))
    return out
