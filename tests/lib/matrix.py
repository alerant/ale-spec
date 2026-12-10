"""The installation matrix — from the installer's own lists, not from a fixed number.

platforms × prompt languages × project languages × (isolated + one centralized per CI agent)

A new platform or CI agent thus gets in by itself; T0's completeness check reports it if it has
no case.
"""

import importlib.util
import re
from dataclasses import dataclass
from functools import lru_cache

from .config import ROOT

_PLATFORM_CASE = re.compile(r'^\s*([a-z|-]+)\)\s*PLATFORM_CHOICE="\$2"', re.MULTILINE)


@lru_cache(maxsize=1)
def install_helper():
    """`install-helper.py` loaded as a module (its lists and functions are needed)."""
    path = ROOT / "prompts" / "scripts" / "install-helper.py"
    spec = importlib.util.spec_from_file_location("alespec_install_helper", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@lru_cache(maxsize=1)
def platforms():
    """The accepted values of the `--platform` branch of `install.sh`, in source order."""
    text = (ROOT / "install.sh").read_text(encoding="utf-8")
    match = _PLATFORM_CASE.search(text)
    if not match:
        raise SystemExit("matrix: cannot find the platform list in the --platform branch of install.sh")
    return tuple(match.group(1).split("|"))


def langs():
    return tuple(install_helper().SUPPORTED_LANGS)


def ci_agents():
    return tuple(install_helper().SUPPORTED_CI_AGENTS)


def lang_pairs():
    """All four (in general: n²) pairs of prompt language × project language."""
    return tuple((p, q) for p in langs() for q in langs())


@dataclass(frozen=True)
class Combo:
    platform: str
    prompt_lang: str
    project_lang: str
    ci_agent: str = ""          # empty = isolated mode
    training: bool = False      # training installation (`--training-mode`) — only in isolated mode

    @property
    def sdd_mode(self):
        return "centralized" if self.ci_agent else "isolated"

    @property
    def key(self):
        mode = self.ci_agent or "isolated"
        return f"{self.platform}/{self.prompt_lang}-{self.project_lang}/{mode}" + ("/training" if self.training else "")

    def install_args(self, path):
        """The `install.sh` switches for this combination."""
        args = ["--platform", self.platform, "--prompt-lang", self.prompt_lang,
                "--project-lang", self.project_lang, "--path", str(path), "--force",
                "--sdd-mode", self.sdd_mode]
        if self.ci_agent:
            args += ["--ci-agent", self.ci_agent]
            if self.ci_agent == "command":
                args += ["--ci-agent-command", COMMAND_TEMPLATE]
        if self.training:
            args += ["--training-mode"]
        return args


# The fixed command template of the `command` CI branch, meant for tests.
COMMAND_TEMPLATE = "claude -p {prompt} --dangerously-skip-permissions"


def full_matrix():
    combos = []
    for platform in platforms():
        for prompt_lang, project_lang in lang_pairs():
            combos.append(Combo(platform, prompt_lang, project_lang))
            for agent in ci_agents():
                combos.append(Combo(platform, prompt_lang, project_lang, agent))
    return combos


def training_combos():
    """The training installation per platform, with the two single-language pairs (`hu-hu`, `en-en`) —
    not part of the 144 matrix; measured by `T0/training-mode/*` and `T1p/equal`."""
    return [Combo(platform, lang, lang, training=True) for platform in platforms() for lang in ("hu", "en")]


def formula():
    """The matrix formula and the actual count (for `summary.md`)."""
    p, l, c = len(platforms()), len(langs()), len(ci_agents())
    return (f"{p} platforms × {l} prompt languages × {l} project languages × (isolated + {c} CI agents) "
            f"= {p * l * l * (1 + c)}")
