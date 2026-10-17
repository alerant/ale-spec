"""T0 — a telepítési mátrix és a statikus ellenőrzések (tokenköltség nélkül).

Esetek:
- `T0/install/<platform>/<prompt>-<projekt>/<mód>` — a mátrix minden kombinációja friss
  mappába telepítve: a fájlfa, a frontmatter a platform sémája szerint, a hivatkozások
  feloldása, kibontatlan helyőrző nincs, a `.alespec-*` mappák README-je, és az
  összevetés a referencia-jegyzékkel (`tests/golden/manifest.txt`); eltérésnél a `<base>`
  ref telepítéséből tartalmi diff a naplóba;
- `T0/readme-templates` — az `ALESPEC_READMES` minden mappájához van sablon mindkét
  projekt-nyelven (a telepítéskor még nem létező mappákra is);
- `T0/static/script-messages` — a scriptek üzenetei a nyelvi táblából;
- `T0/static/shell-compat` — a telepítők régi shelleken: bash 4-es elem nincs az
  `install.sh`-ban; a `.ps1` ASCII vagy BOM-os, PowerShell 7-es szintaxis nélkül, és a
  Windows PowerShell 5.1 olvasási útján sem csúszik el (`shellcompat.py`);
- `T0/static/pr-open-single-push` — a `09a` (mindkét forrás-fán) a PR-t egyetlen push-sal
  nyitja: a 3–4. szakaszban minden `git commit` és `git push` az első PR-nyitó parancs előtt
  áll, utána nincs; a `cycle-status.md`-ről nem állítja, hogy a PR linkjét hordozza;
- `T0/states/<állapot>` — a fixture kiinduló állapotai a keret szerkezeti kapuin;
- `T0/version-verify` — az `alespec-version.py --verify` ép fán `exit 0`, hiányzó és
  helyben módosított fájllal `exit 1`, a fájlok nevével; a `--check` hálózat nélkül (elérhetetlen
  cím) `exit 0`, egy helyi repó újabb címkéjét pedig jelzi;
- `T0/codex-commands` — a parancsot kiíró script (`phase-close.py`) Codex-telepítésben
  `$as-…`, másutt `/as-…` alakot ír;
- `T0/scripts/<script>/<eset>` — a keret scriptjeinek ágai eldobható git-tárolóban, token
  nélkül (`t0scripts.py`): a kimenet kódja, és megállásnál a javaslat és a parancs;
- `T0/completeness` — minden skillnek, subagentnek, platformnak, CI-ágensnek, telepítő-
  kapcsolónak és hibaüzenetnek van esete (felmentő lista nincs).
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
from .config import GOLDEN, LEGACY_PLATFORM, ROOT

MANIFEST = GOLDEN / "manifest.txt"
IGNORED_PARTS = {"__pycache__"}
IGNORED_FILES = {"alespec-install.json"}          # a forrás commitja és ideje — külön vizsgálva
CLAUDE_TOOLS = {"Read", "Write", "Edit", "MultiEdit", "Bash", "Grep", "Glob", "LS",
                "WebFetch", "WebSearch", "Task", "TodoWrite", "NotebookEdit"}

# A CI-ágens → a `models.json` szakasza (a `command` ágnak nincs `ci_agent`-je).
CI_AGENT_SECTION = {"claude-code": "claude", "cursor": "cursor", "copilot": "copilot",
                    "antigravity": "antigravity"}


def ci_agent_expected(agent):
    """A `.ci/ci-run-skill.sh` beégetett (modell, effort) párja a repó `models.json`-ja szerint;
    None a `command` ágon. `@inherit` → üres modell, `null` → üres effort."""
    section = CI_AGENT_SECTION.get(agent)
    if not section:
        return None
    models = json.loads((ROOT / "prompts" / "models.json").read_text(encoding="utf-8"))
    entry = models.get(section, {}).get("ci_agent") or {}
    model = (entry.get("model") or "").strip()
    return ("" if model in ("@inherit", "inherit") else model), (entry.get("effort") or "")


CI_FILES = ("ci-run-skill.sh", "ci-run-review-merge.sh", "ci-status.sh")
PLACEHOLDERS = [
    (re.compile(r"<!--\s*INCLUDE(?:-ON-DEMAND)?:"), "kibontatlan INCLUDE-marker"),
    (re.compile(r"<(?:sec|field|status|ui):[a-z0-9_]+>"), "kibontatlan nyelvi token"),
    (re.compile(r"<doc(?:-link)?:[^>\s]+>"), "kibontatlan dokumentáció-token"),
    (re.compile(r"<platform-scripts-mappa>|<platform-scripts-dir>"), "kibontatlan scripts-mappa helyőrző"),
    (re.compile(r"\(descriptions\.json\)"), "a `descriptions.json` jelölője maradt"),
]
BLOCK_REF = re.compile(r"((?:\.claude|\.codex|\.agents|\.cursor|\.github)/alespec-blocks/[A-Za-z0-9_.-]+\.md)")
SCRIPT_REF = re.compile(r"(?:\.claude|\.codex|\.agents|\.cursor|\.github)/scripts/([A-Za-z0-9_.-]+\.(?:py|sh))")


# ── segédek ──────────────────────────────────────────────────────────────────

@lru_cache(maxsize=1)
def _refs():
    """A telepített tartalomban változó azonosítók (a dokumentáció-linkek refje)."""
    ih = matrix.install_helper()
    info = ih.source_version(str(ROOT))
    commit = info.get("commit") or ""
    # a `.alespec-docs/` induló fájlja a verziót is kiírja (címke vagy snapshot, ág @ rövid commit)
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
    """{kombináció: {út: sha}} — a centralizált kombinációk az izolált párjukhoz mért
    eltérést tárolják, itt összefésülve."""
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


# ── a telepítés vizsgálata ───────────────────────────────────────────────────

def expected_skills():
    return sorted(deps.skills())


def expected_agents():
    return sorted(deps.agents())


def check_install(combo, dest):
    """A telepített fa vizsgálata; a problémák listája."""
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
        problems.append(f"alespec-install.json hiányzik vagy hibás: {exc}")
    # skillek
    skills_dir = dest / layout.SKILLS_DIR[plat]
    have = sorted(p.name[3:] for p in skills_dir.glob("as-*") if p.is_dir()) if skills_dir.is_dir() else []
    want = expected_skills()
    if have != want:
        problems.append(f"skillek: hiányzik {sorted(set(want) - set(have))}, fölösleges {sorted(set(have) - set(want))}")
    for stem in want:
        f = dest / layout.skill_file(plat, stem)
        if not f.is_file():
            continue
        text = f.read_text(encoding="utf-8")
        parsed = _frontmatter(text)
        if parsed is None:
            problems.append(f"{f.relative_to(dest)}: nincs frontmatter")
            continue
        fm, _ = parsed
        if not fm.get("name"):
            problems.append(f"{f.relative_to(dest)}: üres `name`")
        if not fm.get("description") or fm["description"] in ('""', "''"):
            problems.append(f"{f.relative_to(dest)}: üres `description`")
        # a hívás minta-argumentuma: csak ott, ahol a platform olvassa (Claude, Copilot)
        hint = fm.get("argument-hint")
        if plat in ARGUMENT_HINT_PLATFORMS and (not hint or hint in ('""', "''")):
            problems.append(f"{f.relative_to(dest)}: hiányzó vagy üres `argument-hint`")
        if plat not in ARGUMENT_HINT_PLATFORMS and hint is not None:
            problems.append(f"{f.relative_to(dest)}: `argument-hint` olyan platformon, amely nem olvassa")
        problems += _placeholders(f, dest, text)
        problems += _script_refs(f, dest, text, plat)
        problems += _command_form(f, dest, text, plat)
        for ref in sorted(set(BLOCK_REF.findall(text))):
            if not (dest / ref).is_file():
                problems.append(f"{f.relative_to(dest)}: az igény szerinti blokk nincs meg: {ref}")
    # a projektbe telepített dokumentáció: a projekt nyelvének fája, az induló fájl, a mappán
    # kívülre mutató link nincs (a főoldalé az induló fájlra, a többi URL-re, a kép a mappába)
    docs = dest / ".alespec-docs"
    start = {"hu": "00-KEZDD-ITT.md", "en": "00-START-HERE.md"}[combo.project_lang]
    src_pages = sorted(p.name for p in (ROOT / "docs" / combo.project_lang).glob("*.md"))
    have_pages = sorted(p.name for p in docs.glob("*.md")) if docs.is_dir() else []
    if sorted(src_pages + [start]) != have_pages:
        problems.append(f".alespec-docs/: az oldalak nem egyeznek ({len(have_pages)} vs {len(src_pages) + 1})")
    for f in sorted(docs.glob("*.md")) if docs.is_dir() else []:
        text = f.read_text(encoding="utf-8")
        if "](../" in text:
            problems.append(f"{f.relative_to(dest)}: a mappán kívülre mutató relatív link maradt")
        for m in re.finditer(r"\]\(assets/([^)#\s]+)", text):
            if not (docs / "assets" / m.group(1)).is_file():
                problems.append(f"{f.relative_to(dest)}: a kép nincs a mappában: assets/{m.group(1)}")
    if (docs / "quick-start.md").is_file() and f"]({start})" not in (docs / "quick-start.md").read_text(encoding="utf-8"):
        problems.append(".alespec-docs/quick-start.md: a „vissza a főoldalra” link nem az induló fájlra mutat")
    # az igény szerint betöltött blokkok (`<platform-mappa>/alespec-blocks/`): ugyanúgy feloldottak
    blocks = pdir / "alespec-blocks"
    for f in sorted(blocks.glob("*.md")) if blocks.is_dir() else []:
        text = f.read_text(encoding="utf-8")
        problems += _placeholders(f, dest, text)
        problems += _script_refs(f, dest, text, plat)
        problems += _command_form(f, dest, text, plat)
    # ágensek — csak `as-` előtagú subagent települ (egy projekt saját ágensével nem ütközhet)
    agents_dir = (dest / layout.agent_file(plat, "x")).parent
    if plat.startswith("antigravity"):
        agents_dir = agents_dir.parent
    if agents_dir.is_dir():
        bad = sorted(p.name for p in agents_dir.iterdir() if not p.name.startswith("as-"))
        if bad:
            problems.append(f"{agents_dir.relative_to(dest)}: előtag nélküli subagent: {bad}")
    for name in expected_agents():
        rel = layout.agent_file(plat, name)
        f = dest / rel
        if not f.is_file():
            problems.append(f"{rel}: hiányzik")
            continue
        text = f.read_text(encoding="utf-8")
        problems += _check_agent(plat, name, f, dest, text)
        problems += _placeholders(f, dest, text)
        problems += _command_form(f, dest, text, plat)
    # scriptek
    sdir = dest / layout.SCRIPTS_DIR[plat]
    want_scripts = {p.name for p in static_text.installed_scripts() if p.parent.name == "scripts"}
    have_scripts = {p.name for p in sdir.iterdir() if p.is_file()} if sdir.is_dir() else set()
    missing = sorted(want_scripts - have_scripts)
    if missing:
        problems.append(f"{layout.SCRIPTS_DIR[plat]}: hiányzó scriptek: {missing}")
    for extra in ("lang-keys.json", "phase-close-links.json"):
        if extra not in have_scripts:
            problems.append(f"{layout.SCRIPTS_DIR[plat]}/{extra}: hiányzik")
    # a fázisonkénti effort és a munkamenet modellje csak Copilot alatt (a többi platformon a
    # fájl hiánya a jel); Copilot alatt az ágens effortja `reasoning-effort:`
    if plat == "copilot":
        if "phase-effort.json" not in have_scripts:
            problems.append(f"{layout.SCRIPTS_DIR[plat]}/phase-effort.json: hiányzik")
        cs = dest / ".github" / "copilot" / "settings.json"
        try:
            data = json.loads(cs.read_text(encoding="utf-8"))
            if not data.get("model") or not data.get("effortLevel"):
                problems.append(".github/copilot/settings.json: hiányzik a `model` vagy az `effortLevel`")
        except (OSError, ValueError):
            problems.append(".github/copilot/settings.json: hiányzik vagy hibás")
        for f in sorted((dest / ".github" / "agents").glob("*.agent.md")):
            head = f.read_text(encoding="utf-8").split("---")[1] if f.read_text(encoding="utf-8").startswith("---") else ""
            if re.search(r"^effort:", head, re.M):
                problems.append(f"{f.relative_to(dest)}: `effort:` a `reasoning-effort:` helyett")
    elif "phase-effort.json" in have_scripts:
        problems.append(f"{layout.SCRIPTS_DIR[plat]}/phase-effort.json: csak Copilot-telepítésben állhat")
    lk = sdir / "lang-keys.json"
    if lk.is_file():
        try:
            if json.loads(lk.read_text(encoding="utf-8")).get("lang") != combo.project_lang:
                problems.append("lang-keys.json: nem a projekt nyelve")
        except ValueError:
            problems.append("lang-keys.json: hibás JSON")
    # a centralizált mód `.ci/` mappája
    ci = dest / ".ci"
    if combo.ci_agent:
        for name in CI_FILES:
            if not (ci / name).is_file():
                problems.append(f".ci/{name}: hiányzik")
        if (ci / "ci-run-skill.sh").is_file():
            body = (ci / "ci-run-skill.sh").read_text(encoding="utf-8")
            if f'CI_AGENT="{combo.ci_agent}"' not in body:
                problems.append(f".ci/ci-run-skill.sh: a CI-ágens nincs bedrótozva ({combo.ci_agent})")
            want = ci_agent_expected(combo.ci_agent)
            if want is not None:
                for var, value in zip(("CI_AGENT_MODEL", "CI_AGENT_EFFORT"), want):
                    if f'{var}="{value}"' not in body:
                        problems.append(f".ci/ci-run-skill.sh: a {var} nem a models.json szerinti ({value!r})")
    elif ci.exists():
        problems.append(".ci/: izolált módban nem jöhet létre")
    # a `.alespec-*` mappák README-je
    for d in sorted(dest.glob(".alespec-*")):
        if d.is_dir() and not (d / "README.md").is_file():
            problems.append(f"{d.name}/README.md: hiányzik")
    return problems


ARGUMENT_HINT_PLATFORMS = {"claude", "copilot"}

# A projekt fájlja és a közös fájl: a telepítő írja, de nem tartja nyilván.
UNTRACKED = {".alespec-hooks/sandbox.sh", ".gitignore", ".claude/settings.json", ".github/copilot/settings.json"}


def _check_registry(dest, info, info_file):
    """A nyilvántartás fájllistája (`schema: 2`): minden kiírt keretfájl benne van, helyes
    sha256-tal; a projekt- és a közös fájl nincs benne."""
    out = []
    files = info.get("files")
    if info.get("schema") != 2 or not isinstance(files, dict):
        return ["alespec-install.json: nincs `schema: 2` fájllista"]
    on_disk = {p.relative_to(dest).as_posix() for p in dest.rglob("*")
               if p.is_file() and "__pycache__" not in p.parts}
    for rel, digest in files.items():
        f = dest / rel
        if not f.is_file():
            out.append(f"alespec-install.json: a listában áll, de nincs a fán: {rel}")
        elif hashlib.sha256(f.read_bytes()).hexdigest() != digest:
            out.append(f"alespec-install.json: hibás sha256: {rel}")
    for rel in sorted(UNTRACKED & set(files)):
        out.append(f"alespec-install.json: projekt- vagy közös fájl a listában: {rel}")
    registry = info_file.relative_to(dest).as_posix()
    for rel in sorted(on_disk - set(files) - UNTRACKED - {registry}):
        out.append(f"alespec-install.json: nincs a listában: {rel}")
    return out


# A skill-hívás parancs-alakja (`/as-…`; az út, pl. `skills/as-…`, nem parancs).
COMMAND_FORM = re.compile(r"(?<![\w./$-])([/$])as-[a-z0-9]")


def _command_form(f, dest, text, plat):
    """A Codex a skillt `$as-…` alakban hívja, a többi platform `/as-…`-vel: a telepített
    szövegben csak a platform alakja állhat."""
    want = "$" if plat == "codex" else "/"
    bad = sorted({m.group(0) for m in COMMAND_FORM.finditer(text) if m.group(1) != want})
    return [f"{f.relative_to(dest)}: a skill-hívás alakja nem a platformé ({want}): {bad[:3]}"] if bad else []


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
            out.append(f"{f.relative_to(dest)}: a hivatkozott `{name}` nincs a scripts-mappában")
    return out


def _check_agent(plat, name, f, dest, text):
    rel = f.relative_to(dest)
    out = []
    if plat == "codex":
        try:
            data = tomllib.loads(text)
        except tomllib.TOMLDecodeError as exc:
            return [f"{rel}: hibás TOML: {exc}"]
        for key in ("name", "description", "developer_instructions"):
            if not data.get(key):
                out.append(f"{rel}: üres `{key}`")
        if data.get("name") != name:
            out.append(f"{rel}: a `name` {data.get('name')!r}, nem {name!r}")
        return out
    if plat == LEGACY_PLATFORM:
        try:
            data = json.loads(text)
        except ValueError as exc:
            return [f"{rel}: hibás JSON: {exc}"]
        if data.get("name") != name:
            out.append(f"{rel}: a `name` {data.get('name')!r}, nem {name!r}")
        return out
    parsed = _frontmatter(text)
    if parsed is None:
        return [f"{rel}: nincs frontmatter"]
    fm, fm_text = parsed
    if fm.get("name", "").strip('"') != name:
        out.append(f"{rel}: a `name` {fm.get('name')!r}, nem {name!r}")
    if not fm.get("description"):
        out.append(f"{rel}: üres `description`")
    tools = _tools_list(fm_text)
    if tools is None:
        out.append(f"{rel}: olvashatatlan `tools`")
    elif plat == "antigravity":
        known = {t for ts in matrix.install_helper().ANTIGRAVITY_TOOL_MAP.values() for t in ts}
        bad = [t for t in tools if t not in known]
        if bad:
            out.append(f"{rel}: ismeretlen Antigravity-eszköz: {bad}")
    elif plat in ("claude",):
        bad = [t for t in tools if t not in CLAUDE_TOOLS]
        if bad:
            out.append(f"{rel}: ismeretlen Claude Code eszköz: {bad}")
    return out


def golden_diff(ctx, combo, dest, base, changed):
    """A `<base>` ref telepítése a futás saját mappájába kibontott `git archive`-ból, és a
    tartalmi diff a naplóba. Worktree nincs: a valódi repóba a teszt nem regisztrál semmit,
    és egy megszakadt futás sem hagy maga után beragadt bejegyzést (a munkamappa a futással
    együtt törlődik). A `VERSION` az `export-subst` révén a git nélküli úton kapja a verzióját."""
    src = ctx.workdir / "base-src"
    res = subprocess.run(["git", "archive", "--format=tar", base], cwd=ROOT, capture_output=True)
    if res.returncode != 0:
        ctx.log(f"[a `{base}` forrása nem jött létre: "
                f"{res.stderr.decode('utf-8', 'replace').strip()}]")
        return
    src.mkdir()
    with tarfile.open(fileobj=io.BytesIO(res.stdout)) as tar:
        tar.extractall(src, filter="data")
    bdest = ctx.workdir / "base-proj"
    bdest.mkdir()
    r = layout.install(combo, bdest, src_root=src)
    if r.returncode != 0:
        ctx.log(f"[a `{base}` telepítése bukott: rc={r.returncode}]")
        return
    for rel in changed[:40]:
        a = bdest / rel
        b = Path(dest) / rel
        old = normalise(a.read_bytes()).decode("utf-8", "replace").splitlines(True) if a.is_file() else []
        new = normalise(b.read_bytes()).decode("utf-8", "replace").splitlines(True) if b.is_file() else []
        ctx.log("".join(difflib.unified_diff(old, new, f"{base}:{rel}", f"most:{rel}", n=2))[:20000])


def _install_case(combo, selection, manifest):
    def run(ctx):
        dest = ctx.workdir / "proj"
        dest.mkdir()
        res = layout.install(combo, dest)
        ctx.log(res.stdout[-4000:])
        if res.returncode != 0:
            ctx.log(res.stderr[-4000:])
            return Result("fail", f"a telepítés bukott (rc={res.returncode}): "
                                  f"{(res.stderr or res.stdout).strip().splitlines()[-1:]}")
        problems = check_install(combo, dest)
        hashes = tree_hashes(dest)
        ctx.log(f"[{len(hashes)} fájl]")
        details = {"files": len(hashes)}
        if selection.accept:
            details["hashes"] = hashes
        elif manifest is None:
            problems.append(f"nincs referencia-jegyzék ({MANIFEST.relative_to(ROOT)}) — "
                            f"`--level 0 --accept` hozza létre")
        else:
            want = manifest.get(combo.key)
            if want is None:
                problems.append("a kombináció nincs a referencia-jegyzékben (`--level 0 --accept`)")
            else:
                changed = sorted(r for r in set(want) | set(hashes) if want.get(r) != hashes.get(r))
                if changed:
                    problems.append(f"{len(changed)} fájl eltér a referencia-jegyzéktől: "
                                    f"{', '.join(changed[:6])}{' …' if len(changed) > 6 else ''}")
                    details["changed"] = changed
                    golden_diff(ctx, combo, dest, selection.base, changed)
        for p in problems:
            ctx.log("✗ " + p)
        if problems:
            return Result("fail", f"{len(problems)} hiba — {problems[0]}", details)
        return Result("pass", "", details)
    return run


def finalize(records, selection, run_dir):
    """`--accept`: a referencia-jegyzék újraírása a futás telepítéseiből (a nem futott
    kombinációk sorai megmaradnak). Az eltérések összesítése a futás mappájába kerül."""
    if not selection.accept:
        return None
    got = {r["tags"]["combo"]: r["details"]["hashes"] for r in records
           if r["id"].startswith("T0/install/") and r["status"] == "pass" and "hashes" in r.get("details", {})}
    if not got:
        return "nincs elfogadható telepítés (minden T0/install eset bukott?)"
    old = load_manifest() or {}
    merged = dict(old)
    merged.update(got)
    lines = ["# A T0 referencia-jegyzéke: kombináció · relatív út · SHA-256 (a forrás refje <REF>-re",
             "# cserélve). A centralizált kombinációk az izolált párjukhoz mért eltérést tárolják",
             "# (`-` = a fájl ott nincs). Csak `tests/run-framework-test.py --level 0 --accept` írja."]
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
            changed.append(f"{key}: {len(diff)} fájl — {', '.join(diff[:8])}{' …' if len(diff) > 8 else ''}")
    (run_dir / "accept.md").write_text("# Elfogadott változások\n\n" +
                                       ("\n".join(f"- {c}" for c in changed) or "nincs változás") + "\n",
                                       encoding="utf-8")
    return f"a referencia-jegyzék frissítve: {len(got)} kombináció, {len(changed)} változott (accept.md)"


# ── a többi eset ─────────────────────────────────────────────────────────────

def _readme_templates(ctx):
    ih = matrix.install_helper()
    problems = []
    for folder, name in ih.ALESPEC_READMES.items():
        for lang in matrix.langs():
            p = ROOT / "prompts" / "lang" / lang / name
            if not p.is_file():
                problems.append(f"{folder}: nincs README-sablon: prompts/lang/{lang}/{name}")
    for p in problems:
        ctx.log(p)
    return Result("fail", "; ".join(problems)) if problems else Result("pass")


def _static_messages(ctx):
    problems = static_text.check()
    for p in problems:
        ctx.log(p)
    if problems:
        return Result("fail", f"{len(problems)} script-üzenet a nyelvi táblán kívül "
                              f"(első: {problems[0]})")
    return Result("pass")


def _shell_compat(ctx):
    problems = shellcompat.check()
    for p in problems:
        ctx.log(p)
    if problems:
        return Result("fail", f"{len(problems)} régi-shell probléma — {problems[0]}")
    return Result("pass")


PR_OPEN_RE = re.compile(r"\b(?:gh pr create|glab mr create)\b")
PR_PUSH_RE = re.compile(r"\bgit (?:commit|push)\b")
PR_LINK_RE = re.compile(r"PR link", re.IGNORECASE)


def pr_open_problems(text, label):
    """A `09a` 3–4. szakasza: a commit és a push a PR nyitása előtt, utána egyik sem."""
    problems = []
    m = re.search(r"^## 3\.", text, re.M)
    if not m:
        return [f"{label}: nincs `## 3.` szakasz"]
    end = re.search(r"^## (?![34]\.)", text[m.end():], re.M)
    body = text[m.start(): m.end() + end.start() if end else len(text)]
    opened = PR_OPEN_RE.search(body)
    if not opened:
        return [f"{label}: a 3–4. szakaszban nincs PR-nyitó parancs (`gh pr create` / `glab mr create`)"]
    for hit in PR_PUSH_RE.finditer(body, opened.end()):
        line = body[:hit.start()].count("\n") + text[:m.start()].count("\n") + 1
        problems.append(f"{label}:{line}: `{hit.group(0)}` a PR megnyitása után")
    if not PR_PUSH_RE.search(body, 0, opened.start()):
        problems.append(f"{label}: a PR megnyitása előtt nincs `git push`")
    for no, line in enumerate(text.splitlines(), 1):
        if "cycle-status" in line and PR_LINK_RE.search(line):
            problems.append(f"{label}:{no}: a `cycle-status.md` a PR linkjével — a script nem ír PR-linket")
    return problems


def _pr_open_single_push(ctx):
    problems = []
    for lang in matrix.langs():
        rel = f"prompts/skills-{lang}/09a-create-pr.md"
        problems += pr_open_problems((ROOT / rel).read_text(encoding="utf-8"), rel)
    for p in problems:
        ctx.log(p)
    return Result("fail", f"{len(problems)} hiba — {problems[0]}") if problems else Result("pass")


def _version_verify(ctx):
    from .matrix import Combo
    dest = ctx.workdir / "proj"
    dest.mkdir()
    res = layout.install(Combo("claude", "en", "hu"), dest)
    if res.returncode != 0:
        return Result("fail", f"a telepítés bukott (rc={res.returncode})")
    script = [sys.executable, str(dest / ".claude/scripts/alespec-version.py")]
    problems = []

    def run(*args):
        return ctx.run(script + list(args), cwd=dest, stdin_devnull=True, timeout=60)

    r = run("--verify")
    if r.returncode != 0:
        problems.append(f"--verify ép fán rc={r.returncode}: {r.stdout[-200:]}")
    (dest / ".claude/skills/as-version/SKILL.md").unlink()
    with open(dest / ".claude/scripts/round-log.py", "a", encoding="utf-8") as f:
        f.write("# saját\n")
    r = run("--verify")
    if r.returncode != 1 or ".claude/skills/as-version/SKILL.md" not in r.stdout \
            or ".claude/scripts/round-log.py" not in r.stdout:
        problems.append(f"--verify eltéréssel rc={r.returncode}: {r.stdout[-300:]}")
    reg = dest / ".claude/alespec-install.json"
    info = json.loads(reg.read_text(encoding="utf-8"))
    info["source_url"] = "https://127.0.0.1:9/nincs.git"
    reg.write_text(json.dumps(info), encoding="utf-8")
    r = run("--check")
    if r.returncode != 0:
        problems.append(f"--check hálózat nélkül rc={r.returncode}")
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
        problems.append(f"--check az újabb címkét nem jelezte (rc={r.returncode}): {r.stdout[-200:]}")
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
            return Result("fail", f"{plat}: a telepítés bukott (rc={res.returncode})")
        script = dest / layout.SCRIPTS_DIR[plat] / "phase-close.py"
        r = ctx.run([sys.executable, str(script), "--phase", "03b", "--result", "pass",
                     "--cycle", "specs/cycle-01-x"], cwd=dest, stdin_devnull=True, timeout=60)
        if want not in r.stdout:
            problems.append(f"{plat}: a phase-close nem `{want}`-t ír (rc={r.returncode}): {r.stdout[-200:]}")
    for p in problems:
        ctx.log(p)
    return Result("fail", problems[0][:300]) if problems else Result("pass")


def _state_case(name, lang):
    def run(ctx):
        from . import fixture
        return fixture.check_state(ctx, name, lang)
    return run


def _completeness(ctx):
    from . import catalog
    problems = catalog.completeness_problems()
    for p in problems:
        ctx.log(p)
    if problems:
        return Result("fail", f"{len(problems)} hiány — {problems[0]}")
    return Result("pass")


def cases(scope, selection):
    manifest = None if selection.accept else load_manifest()
    out = []
    for combo in selection.combos():
        out.append(Case(id=f"T0/install/{combo.key}", layer="T0",
                        run=_install_case(combo, selection, manifest),
                        tags={"combo": combo.key, "platform": combo.platform}))
    if not selection.accept:
        out.append(Case(id="T0/readme-templates", layer="T0", run=_readme_templates))
        out.append(Case(id="T0/static/script-messages", layer="T0", run=_static_messages))
        out.append(Case(id="T0/static/shell-compat", layer="T0", run=_shell_compat))
        out.append(Case(id="T0/static/pr-open-single-push", layer="T0", run=_pr_open_single_push))
        out.append(Case(id="T0/version-verify", layer="T0", run=_version_verify))
        out.append(Case(id="T0/codex-commands", layer="T0", run=_codex_commands))
        from . import fixture
        for name, lang in fixture.states():
            out.append(Case(id=f"T0/states/{name}/{lang}", layer="T0", run=_state_case(name, lang),
                            tags={"state": name, "project_lang": lang}))
        from . import t0scripts
        out.extend(t0scripts.cases())
        out.append(Case(id="T0/completeness", layer="T0", run=_completeness))
    return out
