"""The installed tree per platform — the layers use this (it lives in one place)."""

import os
import subprocess
from pathlib import Path

from .config import ROOT

SKILLS_DIR = {
    "claude": ".claude/skills", "codex": ".agents/skills", "antigravity": ".agents/skills",
    "antigravity-legacy": ".agents/skills", "cursor": ".cursor/skills", "copilot": ".github/skills",
}
SCRIPTS_DIR = {
    "claude": ".claude/scripts", "codex": ".codex/scripts", "antigravity": ".agents/scripts",
    "antigravity-legacy": ".agents/scripts", "cursor": ".cursor/scripts", "copilot": ".github/scripts",
}
PLATFORM_DIR = {
    "claude": ".claude", "codex": ".codex", "antigravity": ".agents",
    "antigravity-legacy": ".agents", "cursor": ".cursor", "copilot": ".github",
}


def agent_file(platform, name):
    """The agent's installed file relative to the project root."""
    return {
        "claude": f".claude/agents/{name}.md",
        "codex": f".codex/agents/{name}.toml",
        "antigravity": f".agents/agents/{name}/agent.md",
        "antigravity-legacy": f".agents/agents/{name}/agent.json",
        "cursor": f".cursor/agents/{name}.md",
        "copilot": f".github/agents/{name}.agent.md",
    }[platform]


def skill_file(platform, stem):
    return f"{SKILLS_DIR[platform]}/as-{stem}/SKILL.md"


def install(combo, dest, src_root=None, env=None, timeout=300, extra_args=()):
    """`install.sh` with the combination into an (existing) target folder; returns the output."""
    src = Path(src_root or ROOT)
    run_env = dict(os.environ if env is None else env)
    run_env.setdefault("NO_COLOR", "1")
    run_env.setdefault("ALESPEC_NO_HISTORY", "1")
    return subprocess.run([str(src / "install.sh"), *combo.install_args(dest), *extra_args],
                          capture_output=True, text=True, stdin=subprocess.DEVNULL,
                          timeout=timeout, env=run_env)
