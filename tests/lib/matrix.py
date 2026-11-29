"""A telepítési mátrix — a telepítő saját listáiból, nem rögzített számból.

platformok × prompt-nyelvek × projekt-nyelvek × (izolált + CI-ágensenként egy centralizált)

Egy új platform vagy CI-ágens így magától bekerül; a T0 teljesség-ellenőrzése jelez,
ha nincs hozzá eset.
"""

import importlib.util
import re
from dataclasses import dataclass
from functools import lru_cache

from .config import ROOT

_PLATFORM_CASE = re.compile(r'^\s*([a-z|-]+)\)\s*PLATFORM_CHOICE="\$2"', re.MULTILINE)


@lru_cache(maxsize=1)
def install_helper():
    """Az `install-helper.py` modulként betöltve (a listái és a függvényei kellenek)."""
    path = ROOT / "prompts" / "scripts" / "install-helper.py"
    spec = importlib.util.spec_from_file_location("alespec_install_helper", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@lru_cache(maxsize=1)
def platforms():
    """Az `install.sh` `--platform` ágának elfogadott értékei, a forrás sorrendjében."""
    text = (ROOT / "install.sh").read_text(encoding="utf-8")
    match = _PLATFORM_CASE.search(text)
    if not match:
        raise SystemExit("matrix: az install.sh --platform ágában nem találom a platformlistát")
    return tuple(match.group(1).split("|"))


def langs():
    return tuple(install_helper().SUPPORTED_LANGS)


def ci_agents():
    return tuple(install_helper().SUPPORTED_CI_AGENTS)


def lang_pairs():
    """A prompt-nyelv × projekt-nyelv mind a négy (általánosan: n²) párja."""
    return tuple((p, q) for p in langs() for q in langs())


@dataclass(frozen=True)
class Combo:
    platform: str
    prompt_lang: str
    project_lang: str
    ci_agent: str = ""          # üres = izolált mód
    training: bool = False      # gyakorló telepítés (`--training-mode`) — csak izolált módban

    @property
    def sdd_mode(self):
        return "centralized" if self.ci_agent else "isolated"

    @property
    def key(self):
        mode = self.ci_agent or "isolated"
        return f"{self.platform}/{self.prompt_lang}-{self.project_lang}/{mode}" + ("/training" if self.training else "")

    def install_args(self, path):
        """Az `install.sh` kapcsolói ehhez a kombinációhoz."""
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


# A `command` CI-ág rögzített, tesztre szánt parancs-sablonja.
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
    """A gyakorló telepítés platformonként, a két egynyelvű párral (`hu-hu`, `en-en`) — nem része a
    144-es mátrixnak; a `T0/training-mode/*` és a `T1p/equal` méri."""
    return [Combo(platform, lang, lang, training=True) for platform in platforms() for lang in ("hu", "en")]


def formula():
    """A mátrix képlete és a tényleges darabszám (a `summary.md`-be)."""
    p, l, c = len(platforms()), len(langs()), len(ci_agents())
    return (f"{p} platform × {l} prompt-nyelv × {l} projekt-nyelv × (izolált + {c} CI-ágens) "
            f"= {p * l * l * (1 + c)}")
