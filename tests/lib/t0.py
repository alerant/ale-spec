"""T0 — the install matrix and the static checks (token-free).

Cases:
- `T0/install/<platform>/<prompt>-<project>/<mode>` — every combination of the matrix installed
  into a fresh dir: the file tree, the frontmatter per the platform's schema, resolution of the
  references, no unexpanded placeholder, the README of the `.alespec-*` dirs, and the
  comparison with the reference manifest (`tests/golden/manifest.txt`); on a mismatch a content
  diff from an install of the `<base>` ref goes to the log;
- `T0/readme-templates` — every dir of `ALESPEC_READMES` has a template in both project
  languages (also for dirs that do not exist yet at install time);
- `T0/static/script-messages` — the scripts' messages come from the language table;
- `T0/static/shell-compat` — the installers on old shells: no bash 4 feature in
  `install.sh`; the `.ps1` files are ASCII or have a BOM, without PowerShell 7 syntax, and do
  not break on the Windows PowerShell 5.1 read path either (`shellcompat.py`);
- `T0/static/asdev-english` — the asdev tooling and the framework's tests are in English (`asdev_english.py`);
- `T0/static/pr-open-single-push` — `09a` (in both source trees) opens the PR with a single
  push: in sections 3–4 every `git commit` and `git push` comes before the first PR-opening
  command, none after it; it does not claim that `cycle-status.md` carries the PR link;
- `T0/version-verify` — `alespec-version.py --verify` is `exit 0` on an intact tree, `exit 1`
  with a missing and a locally modified file, naming the files; `--check` without network
  (unreachable address) is `exit 0`, and it reports a newer tag of a local repo;
- `T0/codex-commands` — the script printing the command (`phase-close.py`) writes the `$as-…`
  form in a Codex install and `/as-…` elsewhere;
- `T0/scripts/<script>/<case>` — the branches of the framework's scripts in a throwaway git
  repository, without tokens (`t0scripts.py`): the exit code, and on a stop the suggestion and
  the command;
- `T0/e2e-retry/<case>` — the step retry of the end-to-end run with a fake `claude`, without
  tokens: an artificial two-step chain on the end-to-end runner (`first-red-then-green`,
  `twice-red`, `no-retry-budget`); the two frames, the restored workspace and the `summary.md`
  table;
- `T0/completeness` — every platform, CI agent, installer switch and error message has a
  T1/T1′ case, and the scripts have a T0 case (there is no exemption list).
"""

import difflib
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tomllib
from functools import lru_cache
from pathlib import Path

from . import deps, layout, matrix, shellcompat, static_text
from .cases import Case, Result
from .config import FIXTURE, GOLDEN, LEGACY_PLATFORM, ROOT

MANIFEST = GOLDEN / "manifest.txt"
IGNORED_PARTS = {"__pycache__"}
IGNORED_FILES = {"alespec-install.json"}          # the source commit and time — checked separately
CLAUDE_TOOLS = {"Read", "Write", "Edit", "MultiEdit", "Bash", "Grep", "Glob", "LS",
                "WebFetch", "WebSearch", "Task", "TodoWrite", "NotebookEdit"}

# CI agent → its section of `models.json` (the `command` branch has no `ci_agent`).
CI_AGENT_SECTION = {"claude-code": "claude", "cursor": "cursor", "copilot": "copilot",
                    "antigravity": "antigravity"}


def ci_agent_expected(agent):
    """The (model, effort) pair baked into `.ci/ci-run-skill.sh` per the repo's `models.json`;
    None on the `command` branch. `@inherit` → empty model, `null` → empty effort."""
    section = CI_AGENT_SECTION.get(agent)
    if not section:
        return None
    models = json.loads((ROOT / "prompts" / "models.json").read_text(encoding="utf-8"))
    entry = models.get(section, {}).get("ci_agent") or {}
    model = (entry.get("model") or "").strip()
    return ("" if model in ("@inherit", "inherit") else model), (entry.get("effort") or "")


CI_FILES = ("ci-run-skill.sh", "ci-run-review-merge.sh", "ci-status.sh")
PLACEHOLDERS = [
    (re.compile(r"<!--\s*INCLUDE(?:-ON-DEMAND)?:"), "unexpanded INCLUDE marker"),
    (re.compile(r"<(?:sec|field|status|ui):[a-z0-9_]+>"), "unexpanded language token"),
    (re.compile(r"<doc(?:-link)?:[^>\s]+>"), "unexpanded documentation token"),
    (re.compile(r"<platform-scripts-mappa>|<platform-scripts-dir>"), "unexpanded scripts-dir placeholder"),
    (re.compile(r"\(descriptions\.json\)"), "the `descriptions.json` marker remained"),
]
BLOCK_REF = re.compile(r"((?:\.claude|\.codex|\.agents|\.cursor|\.github)/alespec-blocks/[A-Za-z0-9_.-]+\.md)")
SCRIPT_REF = re.compile(r"(?:\.claude|\.codex|\.agents|\.cursor|\.github)/scripts/([A-Za-z0-9_.-]+\.(?:py|sh))")


# ── helpers ──────────────────────────────────────────────────────────────────

@lru_cache(maxsize=1)
def _refs():
    """The identifiers that vary in the installed content (the ref of the documentation links)."""
    ih = matrix.install_helper()
    info = ih.source_version(str(ROOT))
    commit = info.get("commit") or ""
    # the start file of `.alespec-docs/` prints the version too (tag or snapshot, branch @ short commit)
    out = {info.get("docs_ref") or "", commit, commit[:7], info.get("version") or "",
           info.get("branch") or ""}
    return sorted((r for r in out if r and r != "main"), key=len, reverse=True)


def normalise(data, refs=None):
    for r in (refs if refs is not None else _refs()):
        data = data.replace(r.encode(), b"<REF>")
    return data


def tree_hashes(dest, refs=None):
    out = {}
    for p in sorted(Path(dest).rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(dest)
        if IGNORED_PARTS & set(rel.parts) or p.name in IGNORED_FILES:
            continue
        out[rel.as_posix()] = hashlib.sha256(normalise(p.read_bytes(), refs)).hexdigest()
    return out


def load_manifest(path=MANIFEST):
    """{combination: {path: sha}} — the centralized combinations store their difference from
    their isolated pair; merged here."""
    raw = {}
    if not path.is_file():
        return None
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        combo, rel, sha = line.split("\t")
        raw.setdefault(combo, {})[rel] = sha
    full = {}
    for combo, files in raw.items():
        plat, langs, mode = combo.split("/")
        if mode == "isolated":
            full[combo] = dict(files)
    for combo, files in raw.items():
        plat, langs, mode = combo.split("/")
        if mode != "isolated":
            merged = dict(full.get(f"{plat}/{langs}/isolated", {}))
            for rel, sha in files.items():
                if sha == "-":
                    merged.pop(rel, None)
                else:
                    merged[rel] = sha
            full[combo] = merged
    return full


def manifest_lines(combo_key, hashes, isolated_hashes=None):
    if isolated_hashes is None:
        return [f"{combo_key}\t{rel}\t{sha}" for rel, sha in sorted(hashes.items())]
    out = [f"{combo_key}\t{rel}\t{sha}" for rel, sha in sorted(hashes.items())
           if isolated_hashes.get(rel) != sha]
    out += [f"{combo_key}\t{rel}\t-" for rel in sorted(set(isolated_hashes) - set(hashes))]
    return out


def _frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    if not m:
        return None
    fm = {}
    for line in m.group(1).splitlines():
        mm = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if mm:
            fm[mm.group(1)] = mm.group(2).strip()
    return fm, m.group(0)


def _tools_list(fm_text):
    m = re.search(r"^tools:\s*(\[.*\])\s*$", fm_text, re.MULTILINE)
    if m:
        try:
            return json.loads(m.group(1))
        except ValueError:
            return None
    m = re.search(r"^tools:\s*\n((?:\s+-\s+.*\n)+)", fm_text, re.MULTILINE)
    if m:
        return [x.strip()[2:].strip().strip('"') for x in m.group(1).splitlines() if x.strip()]
    return []


# ── checking the install ─────────────────────────────────────────────────────

def expected_skills():
    return sorted(deps.skills())


def expected_agents():
    return sorted(deps.agents())


def check_install(combo, dest):
    """Check the installed tree; returns the list of problems."""
    problems = []
    plat = combo.platform
    dest = Path(dest)
    pdir = dest / layout.PLATFORM_DIR[plat]
    # alespec-install.json
    info_file = pdir / "alespec-install.json"
    try:
        info = json.loads(info_file.read_text(encoding="utf-8"))
        if info.get("platform") not in (plat, None) and plat != LEGACY_PLATFORM:
            problems.append(f"alespec-install.json: platform {info.get('platform')!r}")
        problems += _check_registry(dest, info, info_file)
    except (OSError, ValueError) as exc:
        problems.append(f"alespec-install.json missing or invalid: {exc}")
    # skills
    skills_dir = dest / layout.SKILLS_DIR[plat]
    have = sorted(p.name[3:] for p in skills_dir.glob("as-*") if p.is_dir()) if skills_dir.is_dir() else []
    want = expected_skills()
    if have != want:
        problems.append(f"skills: missing {sorted(set(want) - set(have))}, extra {sorted(set(have) - set(want))}")
    for stem in want:
        f = dest / layout.skill_file(plat, stem)
        if not f.is_file():
            continue
        text = f.read_text(encoding="utf-8")
        parsed = _frontmatter(text)
        if parsed is None:
            problems.append(f"{f.relative_to(dest)}: no frontmatter")
            continue
        fm, _ = parsed
        if not fm.get("name"):
            problems.append(f"{f.relative_to(dest)}: empty `name`")
        if not fm.get("description") or fm["description"] in ('""', "''"):
            problems.append(f"{f.relative_to(dest)}: empty `description`")
        # the call's sample argument: only where the platform reads it (Claude, Copilot)
        hint = fm.get("argument-hint")
        if plat in ARGUMENT_HINT_PLATFORMS and (not hint or hint in ('""', "''")):
            problems.append(f"{f.relative_to(dest)}: missing or empty `argument-hint`")
        if plat not in ARGUMENT_HINT_PLATFORMS and hint is not None:
            problems.append(f"{f.relative_to(dest)}: `argument-hint` on a platform that does not read it")
        problems += _placeholders(f, dest, text)
        problems += _script_refs(f, dest, text, plat)
        problems += _command_form(f, dest, text, plat)
        for ref in sorted(set(BLOCK_REF.findall(text))):
            if not (dest / ref).is_file():
                problems.append(f"{f.relative_to(dest)}: the on-demand block is missing: {ref}")
    # the documentation installed into the project: the project language's tree, the start file, no link
    # pointing outside the dir (the main page's to the start file, the others to URLs, images into the dir)
    docs = dest / ".alespec-docs"
    start = {"hu": "00-KEZDD-ITT.md", "en": "00-START-HERE.md"}[combo.project_lang]
    src_pages = sorted(p.name for p in (ROOT / "docs" / combo.project_lang).glob("*.md"))
    have_pages = sorted(p.name for p in docs.glob("*.md")) if docs.is_dir() else []
    if sorted(src_pages + [start]) != have_pages:
        problems.append(f".alespec-docs/: the pages do not match ({len(have_pages)} vs {len(src_pages) + 1})")
    for f in sorted(docs.glob("*.md")) if docs.is_dir() else []:
        text = f.read_text(encoding="utf-8")
        if "](../" in text:
            problems.append(f"{f.relative_to(dest)}: a relative link pointing outside the dir remained")
        for m in re.finditer(r"\]\(assets/([^)#\s]+)", text):
            if not (docs / "assets" / m.group(1)).is_file():
                problems.append(f"{f.relative_to(dest)}: the image is not in the dir: assets/{m.group(1)}")
    if (docs / "quick-start.md").is_file() and f"]({start})" not in (docs / "quick-start.md").read_text(encoding="utf-8"):
        problems.append(".alespec-docs/quick-start.md: the \"back to the main page\" link does not point to the start file")
    # the on-demand blocks (`<platform-dir>/alespec-blocks/`): resolved the same way
    blocks = pdir / "alespec-blocks"
    for f in sorted(blocks.glob("*.md")) if blocks.is_dir() else []:
        text = f.read_text(encoding="utf-8")
        problems += _placeholders(f, dest, text)
        problems += _script_refs(f, dest, text, plat)
        problems += _command_form(f, dest, text, plat)
    # agents — only `as-`-prefixed subagents are installed (they cannot clash with a project's own agent)
    agents_dir = (dest / layout.agent_file(plat, "x")).parent
    if plat.startswith("antigravity"):
        agents_dir = agents_dir.parent
    if agents_dir.is_dir():
        bad = sorted(p.name for p in agents_dir.iterdir() if not p.name.startswith("as-"))
        if bad:
            problems.append(f"{agents_dir.relative_to(dest)}: subagent without prefix: {bad}")
    for name in expected_agents():
        rel = layout.agent_file(plat, name)
        f = dest / rel
        if not f.is_file():
            problems.append(f"{rel}: missing")
            continue
        text = f.read_text(encoding="utf-8")
        problems += _check_agent(plat, name, f, dest, text)
        problems += _placeholders(f, dest, text)
        problems += _command_form(f, dest, text, plat)
    # scripts
    sdir = dest / layout.SCRIPTS_DIR[plat]
    want_scripts = {p.name for p in static_text.installed_scripts() if p.parent.name == "scripts"}
    have_scripts = {p.name for p in sdir.iterdir() if p.is_file()} if sdir.is_dir() else set()
    missing = sorted(want_scripts - have_scripts)
    if missing:
        problems.append(f"{layout.SCRIPTS_DIR[plat]}: missing scripts: {missing}")
    for extra in ("lang-keys.json", "phase-close-links.json"):
        if extra not in have_scripts:
            problems.append(f"{layout.SCRIPTS_DIR[plat]}/{extra}: missing")
    # the per-phase effort and the session model only under Copilot (on the other platforms the
    # file's absence is the signal); under Copilot the agent's effort is `reasoning-effort:`
    if plat == "copilot":
        if "phase-effort.json" not in have_scripts:
            problems.append(f"{layout.SCRIPTS_DIR[plat]}/phase-effort.json: missing")
        cs = dest / ".github" / "copilot" / "settings.json"
        try:
            data = json.loads(cs.read_text(encoding="utf-8"))
            if not data.get("model") or not data.get("effortLevel"):
                problems.append(".github/copilot/settings.json: `model` or `effortLevel` is missing")
        except (OSError, ValueError):
            problems.append(".github/copilot/settings.json: missing or invalid")
        for f in sorted((dest / ".github" / "agents").glob("*.agent.md")):
            head = f.read_text(encoding="utf-8").split("---")[1] if f.read_text(encoding="utf-8").startswith("---") else ""
            if re.search(r"^effort:", head, re.M):
                problems.append(f"{f.relative_to(dest)}: `effort:` instead of `reasoning-effort:`")
            # the Copilot CLI warns about an unknown key on every agent start (measured: 1.0.116)
            extra = [k for k in ("role", "called_by", "inputs", "outputs", "shared") if re.search(rf"^{k}:", head, re.M)]
            if extra:
                problems.append(f"{f.relative_to(dest)}: key unknown to Copilot: {', '.join(extra)}")
    elif "phase-effort.json" in have_scripts:
        problems.append(f"{layout.SCRIPTS_DIR[plat]}/phase-effort.json: allowed only in a Copilot install")
    problems += _check_plugins(combo, dest, sdir)
    # the `/as-brainstorm` working files are local: the installer ignores them (an untracked one stops /as-finish-pr)
    gi = dest / ".gitignore"
    if ".as-brainstorm/*" not in (gi.read_text(encoding="utf-8").splitlines() if gi.is_file() else []):
        problems.append(".gitignore: the `.as-brainstorm/*` line is missing")
    lk = sdir / "lang-keys.json"
    if lk.is_file():
        try:
            if json.loads(lk.read_text(encoding="utf-8")).get("lang") != combo.project_lang:
                problems.append("lang-keys.json: not the project language")
        except ValueError:
            problems.append("lang-keys.json: invalid JSON")
    # the `.ci/` dir of centralized mode
    ci = dest / ".ci"
    if combo.ci_agent:
        for name in CI_FILES:
            if not (ci / name).is_file():
                problems.append(f".ci/{name}: missing")
        if (ci / "ci-run-skill.sh").is_file():
            body = (ci / "ci-run-skill.sh").read_text(encoding="utf-8")
            if f'CI_AGENT="{combo.ci_agent}"' not in body:
                problems.append(f".ci/ci-run-skill.sh: the CI agent is not hard-wired ({combo.ci_agent})")
            want = ci_agent_expected(combo.ci_agent)
            if want is not None:
                for var, value in zip(("CI_AGENT_MODEL", "CI_AGENT_EFFORT"), want):
                    if f'{var}="{value}"' not in body:
                        problems.append(f".ci/ci-run-skill.sh: {var} does not match models.json ({value!r})")
    elif ci.exists():
        problems.append(".ci/: must not be created in isolated mode")
    # the README of the `.alespec-*` dirs
    for d in sorted(dest.glob(".alespec-*")):
        if d.is_dir() and not (d / "README.md").is_file():
            problems.append(f"{d.name}/README.md: missing")
    return problems


# By default the framework installer brings the code of these built-in plugins (without an instance);
# `install-plugin.sh` / `.ps1` installs the rest.
DEFAULT_PLUGINS = ("agent", "command", "mcp", "sonar-local")


def _check_plugins(combo, dest, sdir):
    """The plugin code in `.alespec-plugins/src/` (shared by every agent): exactly the default plugins
    (`DEFAULT_PLUGINS`), all byte-identical to the source files (without `__pycache__`); none left next to the
    scripts; the install record's `plugins` field is `{name: the source version}`; the installer creates no
    instance (`.alespec-plugins/instance/`)."""
    problems = []
    src_root = ROOT / "prompts" / "plugins"
    base = dest / ".alespec-plugins" / "src"
    where = ".alespec-plugins/src"
    if (sdir / "plugins").exists():
        problems.append(f"{sdir.relative_to(dest).as_posix()}/plugins: plugin code next to the scripts (it belongs in {where})")
    got = sorted(d.name for d in base.iterdir() if d.is_dir()) if base.is_dir() else []
    if got != sorted(DEFAULT_PLUGINS):
        problems.append(f"{where}: the installed plugins are {got}, expected: {sorted(DEFAULT_PLUGINS)}")
    want_reg = {}
    for name in DEFAULT_PLUGINS:
        src = src_root / name
        if not (src / "plugin.json").is_file():
            problems.append(f"prompts/plugins/{name}: the default plugin is missing from the source")
            continue
        want_reg[name] = json.loads((src / "plugin.json").read_text(encoding="utf-8"))["version"]
        for f in sorted(p for p in src.rglob("*") if p.is_file() and "__pycache__" not in p.parts):
            rel = f.relative_to(src).as_posix()
            inst = base / name / rel
            if not inst.is_file():
                problems.append(f"{where}/{name}/{rel}: missing")
            elif inst.read_bytes() != f.read_bytes():
                problems.append(f"{where}/{name}/{rel}: differs from the source")
    info_file = sdir.parent / "alespec-install.json"
    if info_file.is_file():
        try:
            reg = json.loads(info_file.read_text(encoding="utf-8")).get("plugins")
        except ValueError:
            reg = None
        if reg != want_reg:
            problems.append(f"{info_file.relative_to(dest).as_posix()}: the `plugins` field is {reg!r}, expected: {want_reg!r}")
    # the installer creates the dir with the README, but never an instance (subdir, other file)
    extra = sorted(x.name for x in (dest / ".alespec-plugins").iterdir() if x.name not in ("README.md", "src")) \
        if (dest / ".alespec-plugins").is_dir() else []
    if extra:
        problems.append(f".alespec-plugins/: the installer must not create an instance: {extra}")
    if not (dest / ".alespec-plugins" / "README.md").is_file():
        problems.append(".alespec-plugins/README.md: the installer did not create it")
    return problems


ARGUMENT_HINT_PLATFORMS = {"claude", "copilot"}

# The project file and the shared files: the installer writes them but does not record them.
UNTRACKED = {".alespec-hooks/sandbox.sh", ".gitignore", ".claude/settings.json", ".github/copilot/settings.json"}


def _check_registry(dest, info, info_file):
    """The install record's file list (`schema: 2`): every framework file written is in it, with the
    correct sha256; the project file and the shared files are not in it."""
    out = []
    files = info.get("files")
    if info.get("schema") != 2 or not isinstance(files, dict):
        return ["alespec-install.json: no `schema: 2` file list"]
    on_disk = {p.relative_to(dest).as_posix() for p in dest.rglob("*")
               if p.is_file() and "__pycache__" not in p.parts}
    for rel, digest in files.items():
        f = dest / rel
        if not f.is_file():
            out.append(f"alespec-install.json: listed but not in the tree: {rel}")
        elif hashlib.sha256(f.read_bytes()).hexdigest() != digest:
            out.append(f"alespec-install.json: wrong sha256: {rel}")
    for rel in sorted(UNTRACKED & set(files)):
        out.append(f"alespec-install.json: project or shared file in the list: {rel}")
    registry = info_file.relative_to(dest).as_posix()
    for rel in sorted(on_disk - set(files) - UNTRACKED - {registry}):
        out.append(f"alespec-install.json: not in the list: {rel}")
    return out


# The command form of a skill call (`/as-…`; a path, e.g. `skills/as-…`, is not a command).
COMMAND_FORM = re.compile(r"(?<![\w./$-])([/$])as-[a-z0-9]")


def _command_form(f, dest, text, plat):
    """Codex calls a skill as `$as-…`, the other platforms with `/as-…`: the installed text may
    only contain the platform's form."""
    want = "$" if plat == "codex" else "/"
    bad = sorted({m.group(0) for m in COMMAND_FORM.finditer(text) if m.group(1) != want})
    return [f"{f.relative_to(dest)}: the skill-call form is not the platform's ({want}): {bad[:3]}"] if bad else []


def _placeholders(f, dest, text):
    out = []
    for rx, what in PLACEHOLDERS:
        m = rx.search(text)
        if m:
            line = text.count("\n", 0, m.start()) + 1
            out.append(f"{f.relative_to(dest)}:{line}: {what}: {m.group(0)[:40]!r}")
    return out


def _script_refs(f, dest, text, plat):
    out = []
    sdir = dest / layout.SCRIPTS_DIR[plat]
    for name in sorted(set(SCRIPT_REF.findall(text))):
        if not (sdir / name).is_file():
            out.append(f"{f.relative_to(dest)}: the referenced `{name}` is not in the scripts dir")
    return out


def _check_agent(plat, name, f, dest, text):
    rel = f.relative_to(dest)
    out = []
    if plat == "codex":
        try:
            data = tomllib.loads(text)
        except tomllib.TOMLDecodeError as exc:
            return [f"{rel}: invalid TOML: {exc}"]
        for key in ("name", "description", "developer_instructions"):
            if not data.get(key):
                out.append(f"{rel}: empty `{key}`")
        if data.get("name") != name:
            out.append(f"{rel}: `name` is {data.get('name')!r}, not {name!r}")
        return out
    if plat == LEGACY_PLATFORM:
        try:
            data = json.loads(text)
        except ValueError as exc:
            return [f"{rel}: invalid JSON: {exc}"]
        if data.get("name") != name:
            out.append(f"{rel}: `name` is {data.get('name')!r}, not {name!r}")
        return out
    parsed = _frontmatter(text)
    if parsed is None:
        return [f"{rel}: no frontmatter"]
    fm, fm_text = parsed
    if fm.get("name", "").strip('"') != name:
        out.append(f"{rel}: `name` is {fm.get('name')!r}, not {name!r}")
    if not fm.get("description"):
        out.append(f"{rel}: empty `description`")
    tools = _tools_list(fm_text)
    if tools is None:
        out.append(f"{rel}: unreadable `tools`")
    elif plat == "antigravity":
        known = {t for ts in matrix.install_helper().ANTIGRAVITY_TOOL_MAP.values() for t in ts}
        bad = [t for t in tools if t not in known]
        if bad:
            out.append(f"{rel}: unknown Antigravity tool: {bad}")
    elif plat in ("claude",):
        bad = [t for t in tools if t not in CLAUDE_TOOLS]
        if bad:
            out.append(f"{rel}: unknown Claude Code tool: {bad}")
    return out


def golden_diff(ctx, combo, dest, base, changed):
    """Install the `<base>` ref from a `git archive` extracted into the run's own dir, and write the
    content diff to the log. No worktree: the test registers nothing in the real repo, and an
    interrupted run leaves no stuck entry behind (the work dir is deleted with the run). `VERSION`
    gets its version on the git-less path through `export-subst`."""
    src = ctx.workdir / "base-src"
    res = subprocess.run(["git", "archive", "--format=tar", base], cwd=ROOT, capture_output=True)
    if res.returncode != 0:
        ctx.log(f"[the `{base}` source was not created: "
                f"{res.stderr.decode('utf-8', 'replace').strip()}]")
        return
    src.mkdir()
    with tarfile.open(fileobj=io.BytesIO(res.stdout)) as tar:
        tar.extractall(src, filter="data")
    bdest = ctx.workdir / "base-proj"
    bdest.mkdir()
    r = layout.install(combo, bdest, src_root=src)
    if r.returncode != 0:
        ctx.log(f"[the `{base}` install failed: rc={r.returncode}]")
        return
    for rel in changed[:40]:
        a = bdest / rel
        b = Path(dest) / rel
        old = normalise(a.read_bytes()).decode("utf-8", "replace").splitlines(True) if a.is_file() else []
        new = normalise(b.read_bytes()).decode("utf-8", "replace").splitlines(True) if b.is_file() else []
        ctx.log("".join(difflib.unified_diff(old, new, f"{base}:{rel}", f"now:{rel}", n=2))[:20000])


def _install_case(combo, selection, manifest):
    def run(ctx):
        dest = ctx.workdir / "proj"
        dest.mkdir()
        res = layout.install(combo, dest)
        ctx.log(res.stdout[-4000:])
        if res.returncode != 0:
            ctx.log(res.stderr[-4000:])
            return Result("fail", f"the install failed (rc={res.returncode}): "
                                  f"{(res.stderr or res.stdout).strip().splitlines()[-1:]}")
        problems = check_install(combo, dest)
        hashes = tree_hashes(dest)
        ctx.log(f"[{len(hashes)} files]")
        details = {"files": len(hashes)}
        if selection.accept:
            details["hashes"] = hashes
        elif manifest is None:
            problems.append(f"no reference manifest ({MANIFEST.relative_to(ROOT)}) — "
                            f"`--level 0 --accept` creates it")
        else:
            want = manifest.get(combo.key)
            if want is None:
                problems.append("the combination is not in the reference manifest (`--level 0 --accept`)")
            else:
                changed = sorted(r for r in set(want) | set(hashes) if want.get(r) != hashes.get(r))
                if changed:
                    problems.append(f"{len(changed)} files differ from the reference manifest: "
                                    f"{', '.join(changed[:6])}{' …' if len(changed) > 6 else ''}")
                    details["changed"] = changed
                    golden_diff(ctx, combo, dest, selection.base, changed)
        for p in problems:
            ctx.log("✗ " + p)
        if problems:
            return Result("fail", f"{len(problems)} problems — {problems[0]}", details)
        return Result("pass", "", details)
    return run


def finalize(records, selection, run_dir):
    """`--accept`: rewrite the reference manifest from the run's installs (the rows of the
    combinations that did not run remain). The summary of the differences goes to the run dir."""
    if not selection.accept:
        return None
    got = {r["tags"]["combo"]: r["details"]["hashes"] for r in records
           if r["id"].startswith("T0/install/") and r["status"] == "pass" and "hashes" in r.get("details", {})}
    if not got:
        return "no acceptable install (did every T0/install case fail?)"
    old = load_manifest() or {}
    merged = dict(old)
    merged.update(got)
    lines = ["# The T0 reference manifest: combination · relative path · SHA-256 (the source ref replaced",
             "# by <REF>). The centralized combinations store their difference from their isolated pair",
             "# (`-` = the file is not there). Written only by `tests/run-framework-test.py --level 0 --accept`."]
    for key in sorted(merged):
        plat, langs, mode = key.split("/")
        iso = merged.get(f"{plat}/{langs}/isolated") if mode != "isolated" else None
        lines += manifest_lines(key, merged[key], iso)
    GOLDEN.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text("\n".join(lines) + "\n", encoding="utf-8")
    changed = []
    for key, hashes in sorted(got.items()):
        before = old.get(key, {})
        diff = sorted(r for r in set(before) | set(hashes) if before.get(r) != hashes.get(r))
        if diff:
            changed.append(f"{key}: {len(diff)} files — {', '.join(diff[:8])}{' …' if len(diff) > 8 else ''}")
    (run_dir / "accept.md").write_text("# Accepted changes\n\n" +
                                       ("\n".join(f"- {c}" for c in changed) or "no change") + "\n",
                                       encoding="utf-8")
    return f"reference manifest updated: {len(got)} combinations, {len(changed)} changed (accept.md)"


# ── the other cases ──────────────────────────────────────────────────────────

def _readme_templates(ctx):
    ih = matrix.install_helper()
    problems = []
    for folder, name in ih.ALESPEC_READMES.items():
        for lang in matrix.langs():
            p = ROOT / "prompts" / "lang" / lang / name
            if not p.is_file():
                problems.append(f"{folder}: no README template: prompts/lang/{lang}/{name}")
    for p in problems:
        ctx.log(p)
    return Result("fail", "; ".join(problems)) if problems else Result("pass")


def _static_messages(ctx):
    problems = static_text.check()
    for p in problems:
        ctx.log(p)
    if problems:
        return Result("fail", f"{len(problems)} script messages outside the language table "
                              f"(first: {problems[0]})")
    return Result("pass")


def _shell_compat(ctx):
    problems = shellcompat.check()
    for p in problems:
        ctx.log(p)
    if problems:
        return Result("fail", f"{len(problems)} old-shell problems — {problems[0]}")
    return Result("pass")


PR_OPEN_RE = re.compile(r"\b(?:gh pr create|glab mr create)\b")
PR_PUSH_RE = re.compile(r"\bgit (?:commit|push)\b")
PR_LINK_RE = re.compile(r"PR link", re.IGNORECASE)


def pr_open_problems(text, label):
    """Sections 3–4 of `09a`: the commit and the push before opening the PR, neither after it."""
    problems = []
    m = re.search(r"^## 3\.", text, re.M)
    if not m:
        return [f"{label}: no `## 3.` section"]
    end = re.search(r"^## (?![34]\.)", text[m.end():], re.M)
    body = text[m.start(): m.end() + end.start() if end else len(text)]
    opened = PR_OPEN_RE.search(body)
    if not opened:
        return [f"{label}: no PR-opening command in sections 3–4 (`gh pr create` / `glab mr create`)"]
    for hit in PR_PUSH_RE.finditer(body, opened.end()):
        line = body[:hit.start()].count("\n") + text[:m.start()].count("\n") + 1
        problems.append(f"{label}:{line}: `{hit.group(0)}` after opening the PR")
    if not PR_PUSH_RE.search(body, 0, opened.start()):
        problems.append(f"{label}: no `git push` before opening the PR")
    for no, line in enumerate(text.splitlines(), 1):
        if "cycle-status" in line and PR_LINK_RE.search(line):
            problems.append(f"{label}:{no}: `cycle-status.md` with the PR link — the script writes no PR link")
    return problems


def _pr_open_single_push(ctx):
    problems = []
    for lang in matrix.langs():
        rel = f"prompts/skills-{lang}/09a-create-pr.md"
        problems += pr_open_problems((ROOT / rel).read_text(encoding="utf-8"), rel)
    for p in problems:
        ctx.log(p)
    return Result("fail", f"{len(problems)} problems — {problems[0]}") if problems else Result("pass")


def _asdev_english(ctx):
    """`T0/static/asdev-english` (`L38-D24`): the asdev tooling and the framework's own tests are in English."""
    from .asdev_english import findings
    problems = findings()
    for p in problems:
        ctx.log(p)
    return Result("fail", f"{len(problems)} problems — {problems[0]}") if problems else Result("pass")


def _version_verify(ctx):
    from .matrix import Combo
    dest = ctx.workdir / "proj"
    dest.mkdir()
    res = layout.install(Combo("claude", "en", "hu"), dest)
    if res.returncode != 0:
        return Result("fail", f"the install failed (rc={res.returncode})")
    script = [sys.executable, str(dest / ".claude/scripts/alespec-version.py")]
    problems = []

    def run(*args):
        return ctx.run(script + list(args), cwd=dest, stdin_devnull=True, timeout=60)

    r = run("--verify")
    if r.returncode != 0:
        problems.append(f"--verify on an intact tree rc={r.returncode}: {r.stdout[-200:]}")
    (dest / ".claude/skills/as-version/SKILL.md").unlink()
    with open(dest / ".claude/scripts/round-log.py", "a", encoding="utf-8") as f:
        f.write("# saját\n")
    r = run("--verify")
    if r.returncode != 1 or ".claude/skills/as-version/SKILL.md" not in r.stdout \
            or ".claude/scripts/round-log.py" not in r.stdout:
        problems.append(f"--verify with differences rc={r.returncode}: {r.stdout[-300:]}")
    reg = dest / ".claude/alespec-install.json"
    info = json.loads(reg.read_text(encoding="utf-8"))
    info["source_url"] = "https://127.0.0.1:9/nincs.git"
    reg.write_text(json.dumps(info), encoding="utf-8")
    r = run("--check")
    if r.returncode != 0:
        problems.append(f"--check without network rc={r.returncode}")
    remote = ctx.workdir / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
    work = ctx.workdir / "work"
    subprocess.run(["git", "init", "-q", str(work)], check=True)
    for tag in ("v1.0.0", "v99.0.0"):
        subprocess.run(["git", "-C", str(work), "-c", "user.name=t", "-c", "user.email=t@t", "commit",
                        "-q", "--allow-empty", "-m", tag], check=True)
        subprocess.run(["git", "-C", str(work), "tag", tag], check=True)
    subprocess.run(["git", "-C", str(work), "push", "-q", "--tags", str(remote)], check=True)
    info["source_url"] = str(remote)
    reg.write_text(json.dumps(info), encoding="utf-8")
    r = run("--check")
    if r.returncode != 0 or "v99.0.0" not in r.stdout:
        problems.append(f"--check did not report the newer tag (rc={r.returncode}): {r.stdout[-200:]}")
    for p in problems:
        ctx.log(p)
    return Result("fail", problems[0][:300]) if problems else Result("pass")


def _codex_commands(ctx):
    from .matrix import Combo
    problems = []
    for plat, want in (("codex", "$as-write-tasks"), ("claude", "/as-write-tasks")):
        dest = ctx.workdir / plat
        (dest / "specs/cycle-01-x").mkdir(parents=True)
        (dest / "specs/roadmap.md").write_text("# Roadmap\n", encoding="utf-8")
        res = layout.install(Combo(plat, "en", "en"), dest)
        if res.returncode != 0:
            return Result("fail", f"{plat}: the install failed (rc={res.returncode})")
        script = dest / layout.SCRIPTS_DIR[plat] / "phase-close.py"
        r = ctx.run([sys.executable, str(script), "--phase", "03b", "--result", "pass",
                     "--cycle", "specs/cycle-01-x"], cwd=dest, stdin_devnull=True, timeout=60)
        if want not in r.stdout:
            problems.append(f"{plat}: phase-close does not write `{want}` (rc={r.returncode}): {r.stdout[-200:]}")
    for p in problems:
        ctx.log(p)
    return Result("fail", problems[0][:300]) if problems else Result("pass")


# ── the end-to-end run's step retry, with a fake `claude` ──────────────────────
#
# The fake `claude` lives in the case's work dir (`tests/tools/` is on the end-to-end run's `PATH`,
# where it would catch the real one too; `os.environ` is shared with the parallel cases): the case's
# `ctx` wrapper rewrites a call named `claude` to the stub's absolute path. On each call the stub
# plays the next item of the scenario: `red` → `junk.txt` into the project, without `ok.txt`;
# `green` → `ok.txt`. The first step's check: `ok.txt` exists, `junk.txt` does not — so the second
# attempt can only be green on a restored workspace. The case only calls the interface that the
# old code also has (`Run(lang, model)`, `_step_case`, `_total_case`): with the pre-fix code the
# step fails, without an exception.

E2E_RETRY_SCENARIOS = {
    # name: (the stub per call, whether the retry budget is used up in advance)
    "first-red-then-green": (["red", "green", "green"], False),
    "twice-red": (["red", "red"], False),
    "no-retry-budget": (["red"], True),
}
E2E_RETRY_COSTS = {"red": 0.30, "green": 0.40}

_FAKE_CLAUDE = r'''#!/usr/bin/env python3
import json, sys
from pathlib import Path
state = Path(__file__).with_name("state.json")
st = json.loads(state.read_text())
n = len(st["calls"])
mode = st["plan"][n] if n < len(st["plan"]) else "green"
argv = sys.argv[1:]
budget = argv[argv.index("--max-budget-usd") + 1] if "--max-budget-usd" in argv else None
cost = st["costs"][mode] if n < st["first_step_calls"] else 0.0
st["calls"].append({"mode": mode, "budget": budget, "cwd": str(Path.cwd())})
state.write_text(json.dumps(st))
Path("ok.txt" if mode == "green" else "junk.txt").write_text(mode + "\n")
model = st["model"]
for ev in ({"type": "system", "subtype": "init", "model": model},
           {"type": "assistant", "parent_tool_use_id": None, "message": {"model": model}},
           {"type": "result", "subtype": "success", "total_cost_usd": cost, "modelUsage": {model: {}}}):
    print(json.dumps(ev))
'''


class _StubClaudeCtx:
    """The case's `ctx`, whose `run` rewrites a call named `claude` to the stub."""

    def __init__(self, ctx, stub):
        self._ctx = ctx
        self._stub = str(stub)

    def __getattr__(self, name):
        return getattr(self._ctx, name)

    def run(self, argv, *args, **kwargs):
        argv = list(argv)
        if argv and argv[0] == "claude":
            argv[0] = self._stub
        return self._ctx.run(argv, *args, **kwargs)


class _DescribeSelection:
    skills = set()
    e2e_lang = None
    model = None


def _e2e_retry_case(name):
    def go(ctx):
        from . import e2e
        from .config import E2E_BUDGET_USD, E2E_MODEL_ID
        plan, exhaust = E2E_RETRY_SCENARIOS[name]
        stub_dir = ctx.workdir / "stub"
        stub_dir.mkdir()
        stub = stub_dir / "claude"
        stub.write_text(_FAKE_CLAUDE, encoding="utf-8")
        stub.chmod(0o755)
        state = stub_dir / "state.json"
        # at most two calls of the first step cost money; the second step's cost 0 — so the total's
        # `cost_usd` is the first attempt's cost, and its `retry_cost_usd` the second's
        state.write_text(json.dumps({"plan": plan, "calls": [], "costs": E2E_RETRY_COSTS,
                                     "first_step_calls": 2, "model": E2E_MODEL_ID}),
                         encoding="utf-8")
        sctx = _StubClaudeCtx(ctx, stub)

        run = e2e.Run("hu", None)
        run.root = ctx.workdir / "e2e"
        proj, remote = run.proj("main"), run.remote("main")
        proj.mkdir(parents=True)
        (proj / "README.md").write_text("fixture\n", encoding="utf-8")
        e2e.run_git(["init", "-q", "-b", "main"], cwd=proj)
        e2e.run_git(["add", "-A"], cwd=proj)
        e2e.run_git(["commit", "-q", "-m", "fixture"], cwd=proj)
        e2e.run_git(["init", "-q", "--bare", "-b", "main", str(remote)], cwd=run.root)
        e2e.run_git(["remote", "add", "origin", str(remote)], cwd=proj)
        e2e.run_git(["push", "-q", "-u", "origin", "main"], cwd=proj)
        run.meta["main"] = {"cycle": ""}
        run.finish("env", True)
        if exhaust:
            run.retry_budget.spent = run.retry_budget.total

        first = e2e.Step(skill="02-write-spec", checks=[e2e.file("ok.txt"), e2e.file("junk.txt", exists=False)])
        second = e2e.Step(skill="04-write-tasks", after="02-write-spec", checks=[e2e.file("ok.txt")])
        r1 = e2e._step_case(run, first, [])(sctx)
        r2 = e2e._step_case(run, second, [])(sctx)
        rt = e2e._total_case(run, [first.name, second.name])(sctx)
        calls = json.loads(state.read_text(encoding="utf-8"))["calls"]
        budgets = [c["budget"] for c in calls]
        ctx.log(f"[{name}] the stub's calls: {calls}")
        ctx.log(f"[{name}] step 1: {r1.status} — {r1.reason}; step 2: {r2.status} — {r2.reason}; "
                f"total: {rt.status} — {rt.reason}")

        problems = []
        main_budget = f"{E2E_BUDGET_USD:.2f}"
        if name == "first-red-then-green":
            if r1.status != "pass":
                problems.append(f"the first step is {r1.status} (stub called {len(calls)}×): {r1.reason}")
            if len(calls) != 3:
                problems.append(f"stub called {len(calls)}× (expected: 3 — red, retry, step 2)")
            want_retry = f"{getattr(getattr(run, 'retry_budget', None), 'total', 1.0):.2f}"
            if budgets[:2] != [main_budget, want_retry]:
                problems.append(f"the budgets received: {budgets[:2]} (expected: {main_budget}, then {want_retry})")
            if r2.status != "pass" or rt.status != "pass":
                problems.append(f"step 2 is {r2.status}, the total {rt.status}: {r2.reason or rt.reason}")
            att = (r1.details or {}).get("attempts") or []
            if [a.get("status") for a in att] != ["fail", "pass"]:
                problems.append(f"the step's `attempts`: {[a.get('status') for a in att]} (expected: fail, pass)")
            red, green = E2E_RETRY_COSTS["red"], E2E_RETRY_COSTS["green"]
            if abs((r1.details or {}).get("cost_usd", 0) - (red + green)) > 1e-6:
                problems.append(f"the step's cost is {(r1.details or {}).get('cost_usd')} (expected: {red + green})")
            td = rt.details or {}
            for key, want in (("cost_usd", red), ("retry_cost_usd", green), ("budget_usd", E2E_BUDGET_USD),
                              ("retry_budget_usd", 1.0)):
                if td.get(key) is None or abs(td.get(key) - want) > 1e-6:
                    problems.append(f"the total's `{key}` is {td.get(key)!r} (expected: {want})")
            if first.name not in (td.get("retried") or []):
                problems.append(f"the total's `retried`: {td.get('retried')!r}")
            records = [{"id": f"E2E/hu-hu/{s.name}", "layer": "E2E", "status": r.status, "details": r.details}
                       for s, r in ((first, r1), (second, r2))]
            records.append({"id": "E2E/hu-hu/total", "layer": "E2E", "status": rt.status, "details": td})
            table = "\n".join(_runner_module().e2e_table(records))
            ctx.log(table)
            for want in ("retried", f"{red:.2f} + {green:.2f}", f"of which retry {green:.2f}",
                         f"budget: {E2E_BUDGET_USD:.2f} + 1.00", "**retried steps:** `02-write-spec`"):
                if want not in table:
                    problems.append(f"not in the `summary.md` table: {want!r}")
            line = e2e.describe(_DescribeSelection())[0]
            if main_budget not in line or "1.00" not in line:
                problems.append(f"the `--dry-run` budget line does not show the two budgets: {line!r}")
        elif name == "twice-red":
            if len(calls) != 2:
                problems.append(f"stub called {len(calls)}× (expected: 2 — red, red retry)")
            if budgets[:2] != [main_budget, "1.00"]:
                problems.append(f"the budgets received: {budgets[:2]} (expected: {main_budget}, then 1.00)")
            if r1.status != "fail" or rt.status != "fail":
                problems.append(f"the step is {r1.status}, the total {rt.status} — the twice-red step is hidden")
            if r2.status != "fail" or "failed before it" not in r2.reason:
                problems.append(f"step 2 is {r2.status}: {r2.reason} (expected: did not run)")
        else:  # no-retry-budget
            if len(calls) != 1:
                problems.append(f"stub called {len(calls)}× (expected: 1 — the retry budget is used up)")
            if r1.status != "fail" or "retry budget" not in r1.reason:
                problems.append(f"the step is {r1.status}: {r1.reason} (expected: red, the retry budget is used up)")
            if rt.status != "fail":
                problems.append(f"the total is {rt.status}")
        for p in problems:
            ctx.log("✗ " + p)
        return Result("fail", problems[0][:300]) if problems else Result("pass")
    return go


@lru_cache(maxsize=1)
def _runner_module():
    """`tests/run-framework-test.py` as a module (the function of the `summary.md` table is needed)."""
    import importlib.util
    path = ROOT / "tests" / "run-framework-test.py"
    spec = importlib.util.spec_from_file_location("alespec_run_framework_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _testmo_live(ctx):
    """E12 — the runner of the live Testmo branch: `--testmo-live` without `TESTMO_TOKEN` stops with the
    named error, `exit 2` (it does not call Testmo, the run does not even start); with a token `--dry-run`
    prints the live chain in both languages; the live branch's answer sheets exist in both languages; the
    normal end-to-end run's steps do not use them, `tests/fixture/` has no JUnit runner, and the steps'
    environment does not get the token."""
    import os
    import sys as _sys
    from . import e2e
    problems = []
    script = str(ROOT / "tests" / "run-framework-test.py")
    env = {k: v for k, v in os.environ.items() if k != "TESTMO_TOKEN"}
    r = ctx.run([_sys.executable, script, "--testmo-live", "--dry-run"], cwd=ROOT, env=env, timeout=120)
    out = (r.stdout or "") + (r.stderr or "")
    if r.returncode != 2 or "TESTMO_TOKEN" not in out or "Framework test" in out:
        problems.append(f"without a token: rc={r.returncode} (expected 2, TESTMO_TOKEN named, without a run): "
                        f"{out.strip()[-200:]}")
    for lang in ("hu", "en"):
        r = ctx.run([_sys.executable, script, "--testmo-live", "--dry-run", "--lang", lang], cwd=ROOT,
                    env=dict(env, TESTMO_TOKEN="t0-not-a-token"), timeout=120)
        out = (r.stdout or "") + (r.stderr or "")
        for want in ("type: testmo-live", "00-project-setup.testmo", "07-validate.testmo", e2e.LIVE_VERIFY,
                     f"00-project-setup-testmo.{lang}.md", e2e.TESTMO_INSTANCE):
            if want not in out:
                problems.append(f"--dry-run --lang {lang}: {want!r} is not in the output (rc={r.returncode})")
    for step in e2e.live_steps():
        for lang in ("hu", "en"):
            if not (e2e.ANSWERS / f"{step.answers}.{lang}.md").is_file():
                problems.append(f"missing answer sheet: {step.answers}.{lang}.md")
    for name in e2e.LIVE_ANSWERS.values():
        for lang in ("hu", "en"):
            text = (e2e.ANSWERS / f"{name}.{lang}.md").read_text(encoding="utf-8") \
                if (e2e.ANSWERS / f"{name}.{lang}.md").is_file() else ""
            if "junit" not in text:
                problems.append(f"{name}.{lang}.md: does not prescribe the JUnit runner")
    normal = [s.name for s in e2e.all_steps() if "testmo" in (s.answers or "") or s.workspace == e2e.TESTMO_WS]
    if normal:
        problems.append(f"the normal end-to-end run uses the live branch's answer sheet or workspace: {normal}")
    for lang in ("hu", "en"):
        if "junit" in (e2e.ANSWERS / f"00-project-setup.{lang}.md").read_text(encoding="utf-8"):
            problems.append(f"the normal 00-project-setup.{lang}.md answer sheet prescribes JUnit")
    if (FIXTURE / e2e.JUNIT_RUNNER_PATH).exists():
        problems.append("tests/fixture/ contains a JUnit runner (it belongs to the live branch's environment setup)")
    old = os.environ.get("TESTMO_TOKEN")
    os.environ["TESTMO_TOKEN"] = "t0-not-a-token"
    try:
        if "TESTMO_TOKEN" in e2e.step_env():
            problems.append("the steps' environment gets TESTMO_TOKEN")
    finally:
        if old is None:
            os.environ.pop("TESTMO_TOKEN", None)
        else:
            os.environ["TESTMO_TOKEN"] = old
    for p in problems:
        ctx.log(p)
    return Result("fail", problems[0][:300]) if problems else Result("pass")


# ── the training install (`--training-mode`) ─────────────────────────────────────
TRAINING_SKILLS = ("02-write-spec", "03a-write-code-plan", "03b-write-test-plan", "04-write-tasks", "quick-flow",
                   "05-analyze", "07-validate", "validate-quick-flow")
# the training version of the phase skills: the model decides (shared block), the gate and the phase commit stay
TRAINING_PHASE_NEEDS = {
    "02-write-spec": ("--paths-only", "--temp-only", "phase-commit.py"),
    "03a-write-code-plan": ("--plan-code-only", "phase-commit.py"),
    "03b-write-test-plan": ("--plan-only", "phase-commit.py"),
    "04-write-tasks": ("analyze-gate-check.py specs/cycle-NN-<cycle-name>", "phase-commit.py"),
    "quick-flow": (),
}
TRAINING_MARK = "<!-- alespec:training-version -->"
TRAINING_DECISIONS_MARK = {"hu": "Gyakorló mód — a modell dönt, nem kérdez.", "en": "Training mode — the model decides, it does not ask."}


def _subagents(src_text):
    m = re.search(r"^subagents:\n((?:  - .*\n)+)", src_text, re.M)
    return re.findall(r'agents/([\w-]+)\.md', m.group(1)) if m else []


def training_content_problems(stem, text, src_text, normal=None):
    """The training skill's structure, without tokens: what it keeps, what it leaves out."""
    p = []
    if TRAINING_MARK not in text:
        p.append("the training marker line is missing")
    agents = _subagents(src_text)
    if stem in TRAINING_PHASE_NEEDS:
        if not any(m in text for m in TRAINING_DECISIONS_MARK.values()):
            p.append("the shared training block (`shared/training-decisions.md`) is missing")
        for n in TRAINING_PHASE_NEEDS[stem]:
            if n not in text:
                p.append(f"missing: `{n}`")
        # the source files' length: the training version is at most half of the normal one
        lang = "en" if "Training mode — the model decides" in text else "hu"
        full_src = (ROOT / "prompts" / f"skills-{lang}" / f"{stem}.md").read_text(encoding="utf-8")
        if len(src_text.splitlines()) > len(full_src.splitlines()) // 2:
            p.append(f"longer than half of the normal version: {len(src_text.splitlines())} / {len(full_src.splitlines())} lines")
        # no question round, assumption approval or quality checklist
        for bad in ("INCLUDE:shared/quality-check-", "questions-round", "plan-assumptions"):
            if bad in src_text:
                p.append(f"left in: `{bad}`")
        return p
    if stem == "05-analyze":
        # the model decides on the suggested items and the fixer's questions; the write-scope question stays
        if not any(m in text for m in TRAINING_DECISIONS_MARK.values()):
            p.append("the shared training block (`shared/training-decisions.md`) is missing")
        # one round: no fixer, fix step or closing check; a remaining Must fix → training acceptance
        for fixer in ("as-spec-fixer", "as-plan-fixer", "as-tasks-fixer"):
            if fixer in agents:
                p.append(f"on the subagent list: `{fixer}` (the training `05` does not fix)")
        # the training source itself (the shared blocks and the report template it includes still name them)
        for bad in ("--since HEAD", "write-scope-check.py", "iter-02", "analyze-task.md", "[analyze-loop]"):
            if bad in src_text:
                p.append(f"left in: `{bad}` (the training `05` is one round)")
        if "PASS (gyakorló elfogadás)" not in text and "PASS (training acceptance)" not in text:
            p.append("the training acceptance status (`<status:pass_training>`) is missing")
        if "implement-input-from-prev.md" not in text:
            p.append("the handover file is missing: `implement-input-from-prev.md`")
        rows_an = re.findall(r"^\|[^|\n]*\| `as-analyzer` \|", text, re.M)
        rows_ex = re.findall(r"^\|[^|\n]*\| `as-analyzer-exec` \|", text, re.M)
        if len(rows_an) != 1 or len(rows_ex) != 1:
            p.append(f"the two analyses' table: `as-analyzer` {len(rows_an)}, `as-analyzer-exec` {len(rows_ex)} rows (expected 1 + 1)")
        if re.search(r"^\| `s[123]-[\w-]+` \| `as-analyzer` \|", text, re.M):
            p.append("a scoped `as-analyzer` launch remained (the fourfold analysis)")
        if re.search(r"max X\s*=\s*\d", text) or re.search(r"^#+ .*max X", text, re.M):
            p.append("the loop's `max X` iteration limit remained")
        for need in ("analyze-gate-check.py specs/cycle-NN-<cycle-name> --emit-slices --iteration 1",
                     "--report-only", "phase-commit.py --phase 05"):
            if need not in text and need.replace("<platform-scripts-mappa>", "") not in text:
                p.append(f"missing: `{need}`")
    elif stem == "validate-quick-flow":
        # one round without a fix (`shared/training-qf-validate.md`): the agent's own short review instead of
        # `as-reviewer`, no fixer and no second round; open items go by a training acceptance
        for bad_agent in ("as-reviewer", "as-test-reviewer", "as-implement-fixer", "as-review-fixer"):
            if bad_agent in agents:
                p.append(f"on the subagent list: `{bad_agent}` (the training quick-flow validation is one round)")
        for bad in ("training-round.py fix-begin", "training-round.py fix-end"):
            if bad in src_text:
                p.append(f"left in: `{bad}` (the training quick-flow validation does not fix)")
        # the flow comes from the cycle: the text prescribes no `--flow` (L40-D10, E14)
        if "--flow quick-flow" in text:
            p.append("left in: `--flow quick-flow` (the round runner knows the flow from the cycle)")
        for n in ("training-round.py run", "--type full", "--category <", "training-round.py close",
                  "training-round.py accept", "failed-validation.py next", "--result stop",
                  "phase-commit.py --phase validate-quick-flow"):
            if n not in text:
                p.append(f"missing: `{n}`")
        return p
    else:
        # the short fix loop (at most three rounds): the two fixer agents and the two gates are there,
        # the test review and the confirming full round are not; after the round limit, training acceptance
        if "as-test-reviewer" in agents:
            p.append("on the subagent list: `as-test-reviewer`")
        for need_agent in ("as-implement-fixer", "as-review-fixer"):
            if need_agent not in agents:
                p.append(f"not on the subagent list: `{need_agent}`")
        # `training-round.py` does the mechanical part of the round (at most two rounds, one fix)
        need = ["training-round.py run", "--type full", "--type quick", "training-round.py close",
                "training-round.py fix-begin", "training-round.py fix-end", "training-round.py accept",
                "--require-review", "failed-validation.py next", "--result stop", "--only <"]
        if "--max-fixes 2" in text or "--type full --timestamp" in text:
            p.append("the old manual round steps remained (`--max-fixes 2` / the manual `round-log.py open`)")
        if stem == "07-validate":
            need += ["phase-commit.py --phase 07"]
        else:
            need += ["--category <", "phase-commit.py --phase validate-quick-flow"]
            if "--flow quick-flow" in text:
                p.append("left in: `--flow quick-flow` (the round runner knows the flow from the cycle)")
        for n in need:
            if n not in text:
                p.append(f"missing: `{n}`")
    if "as-reviewer" not in agents and stem != "05-analyze":
        p.append("no `as-reviewer` on the subagent list")
    return p


TRAINING_AGENT_MARK = {"hu": "## Gyakorló telepítés —", "en": "## Training installation —"}


def _training_case(platform):
    def run(ctx):
        problems = []
        for lang in ("hu", "en"):
            normal, training = (matrix.Combo(platform, lang, lang), matrix.Combo(platform, lang, lang, training=True))
            dn, dt = ctx.workdir / f"normal-{lang}", ctx.workdir / f"training-{lang}"
            for combo, dest in ((normal, dn), (training, dt)):
                dest.mkdir()
                res = layout.install(combo, dest)
                if res.returncode != 0:
                    return Result("fail", f"{combo.key}: the install failed (rc={res.returncode}): "
                                          f"{(res.stderr or res.stdout).strip().splitlines()[-1:]}")
            problems += [f"{lang}: {x}" for x in check_install(training, dt)]
            a, b = tree_hashes(dn), tree_hashes(dt)
            diff = sorted(r for r in set(a) | set(b) if a.get(r) != b.get(r))
            # the three training skills, and every file-writing skill that gets the training warning
            # (`<!-- INCLUDE-TRAINING:… -->`) only in a training install
            banner = {f.stem for f in (ROOT / "prompts" / f"skills-{lang}").glob("*.md")
                      if "<!-- INCLUDE-TRAINING:" in f.read_text(encoding="utf-8")}
            # the agents that get a training block (`<!-- INCLUDE-TRAINING:… -->`): the short review and
            # the light fix are in them only in a training install
            tagents = sorted(f.stem for f in (ROOT / "prompts" / f"agents-{lang}").glob("*.md")
                             if "<!-- INCLUDE-TRAINING:" in f.read_text(encoding="utf-8"))
            want = sorted({layout.skill_file(platform, s) for s in set(TRAINING_SKILLS) | banner}
                          | {layout.agent_file(platform, a) for a in tagents})
            # the training phase skills do not include the quality checklists: their blocks are left out
            want = sorted(set(want) | {r for r in diff if "/alespec-blocks/quality-check-" in r})
            if diff != want:
                extra, missing = sorted(set(diff) - set(want)), sorted(set(want) - set(diff))
                problems.append(f"{lang}: the difference is not exactly the training and warning skills and agents: "
                                f"extra {extra[:5]}, missing {missing[:5]}")
            for a in tagents:
                rel = layout.agent_file(platform, a)
                tn, tt = (dn / rel).read_text(encoding="utf-8"), (dt / rel).read_text(encoding="utf-8")
                mark = TRAINING_AGENT_MARK[lang]
                if mark in tn or "INCLUDE-TRAINING" in tn:
                    problems.append(f"{lang}: {rel}: the training block is in the PRODUCTION install too")
                if mark not in tt:
                    problems.append(f"{lang}: {rel}: the training block is missing from the training install")
            # the training acceptance of the analysis: only the training `06` and `manual-test-plan` take it,
            # and only the training `06` reads the handover file of the training `05`
            accept = {"hu": "az elemzés gyakorló elfogadása", "en": "the training acceptance of the analysis"}[lang]
            for stem, marks in (("06-implement", ("implement-input-from-prev.md", accept)),
                                ("manual-test-plan", (accept,))):
                rel = layout.skill_file(platform, stem)
                tn, tt = (dn / rel).read_text(encoding="utf-8"), (dt / rel).read_text(encoding="utf-8")
                for m in marks:
                    if m not in tt:
                        problems.append(f"{lang}: {rel}: missing from the training install: `{m}`")
                    if m in tn:
                        problems.append(f"{lang}: {rel}: in the PRODUCTION install too: `{m}`")
            # the closing of a stopped validation (training only): the training `07` / `validate-quick-flow` always,
            # `09` and `09b` only in a training installation
            stop = {"hu": "a megállt validálás lezárható", "en": "a stopped validation can be closed"}[lang]
            for stem in ("07-validate", "validate-quick-flow", "09-merge-deploy-test", "09b-merge"):
                rel = layout.skill_file(platform, stem)
                tn, tt = (dn / rel).read_text(encoding="utf-8"), (dt / rel).read_text(encoding="utf-8")
                if stop not in tt or "training-accept.py" not in tt or "--stopped" not in tt:
                    problems.append(f"{lang}: {rel}: the training installation lacks the closing of a stopped validation")
                if stop in tn:
                    problems.append(f"{lang}: {rel}: the production installation holds the closing of a stopped validation")
            pdir = layout.PLATFORM_DIR[platform]
            ia = json.loads((dn / pdir / "alespec-install.json").read_text(encoding="utf-8"))
            ib = json.loads((dt / pdir / "alespec-install.json").read_text(encoding="utf-8"))
            if ib.get("training_mode") is not True or "training_mode" in ia:
                problems.append(f"{lang}: the install record's `training_mode` key: normal {ia.get('training_mode')!r}, "
                                f"training {ib.get('training_mode')!r}")
            rest = lambda i: {k: v for k, v in i.items() if k not in ("installed_at", "files", "training_mode")}  # noqa: E731
            if rest(ia) != rest(ib):
                problems.append(f"{lang}: the install record differs beyond `training_mode`")
            for stem in TRAINING_SKILLS:
                rel = layout.skill_file(platform, stem)
                tn, tt = (dn / rel).read_text(encoding="utf-8"), (dt / rel).read_text(encoding="utf-8")
                fn, ft = _frontmatter(tn), _frontmatter(tt)
                if (fn and fn[0]) != (ft and ft[0]):
                    problems.append(f"{lang}: {rel}: the frontmatter differs from the full version's")
                src = (ROOT / "prompts" / f"skills-{lang}" / "training" / f"{stem}.md").read_text(encoding="utf-8")
                problems += [f"{lang}: {rel}: {x}" for x in training_content_problems(stem, tt, src, normal=tn)]
        for p in problems:
            ctx.log("✗ " + p)
        if problems:
            return Result("fail", f"{len(problems)} problems — {problems[0]}"[:300])
        return Result("pass")
    return run


def _completeness(ctx):
    from . import catalog
    problems = catalog.completeness_problems()
    for p in problems:
        ctx.log(p)
    if problems:
        return Result("fail", f"{len(problems)} gaps — {problems[0]}")
    return Result("pass")


# ── the static gates on the repository itself (read-only) ───────────────────

GATE_CASES = {
    "lang-parity": ["prompts/scripts/lang-parity-check.py"],
    "lang-parity-strict": ["prompts/scripts/lang-parity-check.py", "--strict"],
    "product-text": ["prompts/scripts/product-text-check.py", "--check"],
    "docs-tree": ["prompts/scripts/docs-tree-check.py"],
}


def _gate_case(argv):
    def run(ctx):
        r = ctx.run([sys.executable, *argv], cwd=ROOT, timeout=240)
        if r.returncode == 0:
            return Result("pass")
        lines = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()]
        return Result("fail", f"rc={r.returncode}: {' | '.join(lines[-3:])}"[:300])
    return run


def cases(selection):
    manifest = None if selection.accept else load_manifest()
    out = []
    for combo in selection.combos():
        out.append(Case(id=f"T0/install/{combo.key}", layer="T0",
                        run=_install_case(combo, selection, manifest),
                        tags={"combo": combo.key, "platform": combo.platform}))
    if not selection.accept:
        for name, argv in GATE_CASES.items():
            out.append(Case(id=f"T0/gates/{name}", layer="T0", run=_gate_case(argv)))
        out.append(Case(id="T0/readme-templates", layer="T0", run=_readme_templates))
        out.append(Case(id="T0/static/script-messages", layer="T0", run=_static_messages))
        out.append(Case(id="T0/static/shell-compat", layer="T0", run=_shell_compat))
        out.append(Case(id="T0/static/pr-open-single-push", layer="T0", run=_pr_open_single_push))
        out.append(Case(id="T0/static/asdev-english", layer="T0", run=_asdev_english))
        out.append(Case(id="T0/version-verify", layer="T0", run=_version_verify))
        out.append(Case(id="T0/codex-commands", layer="T0", run=_codex_commands))
        for name in E2E_RETRY_SCENARIOS:
            out.append(Case(id=f"T0/e2e-retry/{name}", layer="T0", run=_e2e_retry_case(name)))
        from . import t0scripts
        out.extend(t0scripts.cases())
        out.append(Case(id="T0/testmo-live", layer="T0", run=_testmo_live))
        for platform in sorted({c.platform for c in selection.combos()}):
            out.append(Case(id=f"T0/training-mode/{platform}", layer="T0", run=_training_case(platform),
                            tags={"platform": platform}))
        out.append(Case(id="T0/completeness", layer="T0", run=_completeness))
    return out
