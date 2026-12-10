#!/usr/bin/env python3
import sys
import os
import fnmatch
import hashlib
import json
import re

_ANSI_RE = re.compile(r"\033\[[0-9;]*m")  # színkódok; f-stringen kívül (Python < 3.12)
import shutil
from pathlib import Path

# Az agent azonosítója: a forrás fájlneve ("as-researcher.md") vagy a telepített
# ágens mappájának neve ("as-researcher", .md kiterjesztés nélkül) kerül ide. A ".md"
# levágásával mindkét eset ugyanarra a stem-re fut, így a lenti egyezés-listák
# platformfüggetlenek.
def _agent_stem(filename):
    name = Path(filename).name.lower()
    if name.endswith(".md"):
        name = name[:-3]
    return name

# Konkrét agent-ekhez/skillekhez rendelt models.json kulcs — csak azt kapja
# meg egy stem, amit itt EXPLICIT felsorolunk; minden más a "default" tier-re
# esik. Ez egyetlen, egységes tábla — nincs külön "fázis"-alapú besorolás:
# egy skill (pl. 05-analyze.md, 07-validate.md orchestrátor) önmagában NEM
# kap drága modellt csak azért, mert egy drága subagentet hív.
#
# A "legdrágább" (`deep_reasoning_agent`, jellemzően Opus) tier KIZÁRÓLAG az
# `as-analyzer` agenst illeti: ez a kereszt-fázisos (spec/plan/tasks/conventions)
# konzisztencia-diagnózis — a legmélyebb, leghosszabb-dokumentumos szintézist
# és ellentmondás-/kétértelműség-keresést igénylő pont a teljes folyamatban,
# és egy itt elkövetett hiba a legdrágább downstream-ben (rossz kód épül rossz
# diagnózisra). Minden más — beleértve a fixer-wrappereket (`as-spec-fixer`,
# `as-plan-fixer`, `as-tasks-fixer`, `as-implement-fixer`), amik már egy PONTOS,
# előre azonosított hibalistát kapnak (nem nekik kell felfedezni a problémát,
# csak megoldani/eszkalálni azt), és magukat az orchestrátor-skilleket
# (05-analyze, 07-validate) — a `default` tier-en fut. Az `as-implement-fixer`
# saját anti-"teszt-csalás" garde-ja (06-implement) kifejezetten számol azzal,
# hogy egy olcsóbb LLM futtatja.
#
# A "research_agent" kulcs a legolcsóbb, tisztán mechanikus (nincs benne
# tervezési/architekturális ítélet, sem megbízhatatlanság-érzékeny
# szabadformátumú kimenet-értelmezés) munkára szánt tier:
#   - as-researcher:     kódbázis-/dokumentum-keresés, fan-out + összefoglalás
#   - cycle-status:    csak egy Python scriptet futtat és megjeleníti (0 LLM-ítélet)
#
# Az as-test-runner (tesztek/Sonar/E2E futtatása + eredmény-összegzés) SZÁNDÉKOSAN
# NINCS ezen a legolcsóbb tier-en (`default`-ra esik): több lépéses
# Bash-orchesztrációt végez (portütközés-kezelés, ideiglenes config
# visszaállítása) és projektenként eltérő formátumú teszt-/Sonar-kimenetet
# kell megbízhatóan összegeznie. Egy elgépelt tesztnév vagy félreolvasott
# Sonar-eredmény csendben elronthatja a 07-validate hurok per-item 3-próba
# számlálóját — ez nagyobb kockázat, mint amit a legolcsóbb tier-nél vállalni
# érdemes.
AGENT_MODEL_KEYS = {
    "as-researcher": "research_agent",
    "cycle-status": "research_agent",
    "as-analyzer": "deep_reasoning_agent",
    # a három plugin-alágens: a szint a modell-tier (a `medium` a `default`), az effort a saját sora
    "as-plugin-agent-low": "research_agent",
    "as-plugin-agent-high": "deep_reasoning_agent",
}
# Az `as-analyzer-exec` (6. kategória: végrehajthatóság) SZÁNDÉKOSAN nincs a deep
# tieren: a mechanikus kapu leltára KÉSZEN adja neki a jelölteket (artefaktumok,
# horgonyok, teszt-ígéretek, destruktív műveletek), tehát nem felfedez, hanem egy
# behatárolt listát ítél meg — ez a `default` tier munkája. A felfedező, hosszú
# dokumentumos szintézis maradt az `as-analyzer`-nél.

# Cursor subagent `readonly: true` — CSAK azok az agentek, amelyek biztosan
# SEMMIT nem írnak (a leírásuk is kimondja: „Read-only vagy"): tisztán a hívó
# skillnek adnak vissza megállapítást/összefoglalót, fájlt nem hoznak létre.
# FIGYELEM: a tool-lista nem megbízható jelzés — az `as-test-runner` (report-mappa/config)
# Bash-en keresztül ÍR, hiába nincs a tool-listájában Edit/Write. Az `as-reviewer` (a kör
# review-ja, round-NN/code-review.md) és az `as-test-reviewer` (a tesztek átnézése,
# round-NN/test-review.md) kódot nem módosít, de a saját kimeneti fájlját a `Write`
# eszközzel írja (egy engedélylistás futtató a shell-átirányítást nem engedi). Egyikük
# sincs itt: téves readonly=true megtörné őket.
READONLY_AGENTS = {"as-analyzer", "as-analyzer-exec", "as-researcher", "as-doc-sync-planner"}

# A models.json szerkezete (platformonként):
#
#   "<platform>": {
#     "deep_reasoning_agent": { "model": <str>, "effort": <str> },
#     "default":              { "model": <str>, "effort": <str> },
#     "research_agent":       { "model": <str>, "effort": <str> },
#     "<agent-stem>":         { "effort": <str> }   # opcionális felülírás(ok)
#   }
#
# Két, egymástól FÜGGETLEN tengely:
#   - MODELL: melyik modell fut. Az agent → tier hozzárendelést az
#     AGENT_MODEL_KEYS adja (as-analyzer → deep, as-researcher/cycle-status →
#     research); minden más a `default` tier modelljét kapja.
#   - EFFORT: mennyit "gondolkodik" (thinking-token). Ez NEM esik egybe a
#     modell-tierrel — pl. a fixerek a `default` MODELLEN futnak, de `low`
#     EFFORT jár nekik. Ezért a defaulttól eltérő efforttal bíró agentek a
#     models.json-ban SAJÁT NEVŰ bejegyzésként szerepelnek, csak az `effort`
#     mezővel (a modelljük a default tierből jön).
#
# Feloldási szabály egy agentre (stem):
#   model  = <saját nevű bejegyzés>.model  ha van, különben
#            AGENT_MODEL_KEYS[stem] tier .model, különben default.model
#   effort = <saját nevű bejegyzés>.effort ha van, különben
#            AGENT_MODEL_KEYS[stem] tier .effort, különben default.effort
#
# Így ha egy agentnél a modell nincs külön megadva → default modell; ha az
# effort nincs → az adott tier (vagy a default) effortja. A default effort a
# models.json-ban `high` (biztonságos, mély alapértelmezés).
#
# Az effort NATÍVAN a Claude Code subagent-frontmatter `effort:` mezőjében
# hat. Az Antigravity (agent.md), a Copilot és a Cursor configba is kiírjuk
# (natív mező + látható "Recommended Effort" alert), hogy platformtól
# függetlenül egyetlen helyről (models.json) legyen hangolható.

def _resolve_agent_config(models, platform, filename):
    """Feloldja egy agent (model, effort) párját a fenti szabály szerint.
    Visszaad: (model_str, effort_str)."""
    platform_models = models.get(platform, {})
    stem = _agent_stem(filename)

    override = platform_models.get(stem, {})
    if not isinstance(override, dict):
        override = {}

    tier_key = AGENT_MODEL_KEYS.get(stem, "default")
    tier = platform_models.get(tier_key)
    if not isinstance(tier, dict):
        tier = {}
    default_tier = platform_models.get("default", {})
    if not isinstance(default_tier, dict):
        default_tier = {}

    model = override.get("model") or tier.get("model") or default_tier.get("model", "")

    if "effort" in override:
        effort = override["effort"]
    elif "effort" in tier:
        effort = tier["effort"]
    else:
        effort = default_tier.get("effort", "high")

    return model, effort

def get_model(models, platform, filename):
    model, _ = _resolve_agent_config(models, platform, filename)
    return model

def get_effort(models, platform, filename):
    _, effort = _resolve_agent_config(models, platform, filename)
    return effort

# ── Nyelvi tengelyek (két független beállítás) ─────────────────────────────
# MINDKETTŐ BUILD-TIME beállítás: a telepítés pillanatában dől el, és utána
# nyomtalan — semmilyen runtime-nak (sem a scripteknek, sem a
# `conventions.md`-nek) nem kell tudnia róla. A kettő között NEM az a
# különbség, hogy melyik mikor hat, hanem a HATÓKÖRÜK:
#
# `PROMPT_LANG`  — a PROMPT nyelve: melyik forrás-fából telepítünk
#                  (`prompts/skills-hu` = hu, `prompts/skills-en` = en).
#                  Hatóköre az AGENSNEK szóló instrukciós szöveg. MINDKÉT
#                  nyelv prefixelt mappában él — nincs kitüntetett, suffix
#                  nélküli fa (LG5).
# `PROJECT_LANG` — a PROJEKT nyelve: a `<!-- INCLUDE:lang/... -->` markerek
#                  feloldását választja (`prompts/lang/<lang>/`). Ez a mappa
#                  szándékosan NEM a `shared-<L>/` alatt van: nem a
#                  prompt-nyelvvel mozog, tehát ott duplikáció lenne.
#                  Hatóköre minden, ami a PROJEKTBE kerül vagy a
#                  FELHASZNÁLÓHOZ szól: szó szerint kimondandó mondatok,
#                  fájlba írt sablonok, státusz-kulcsszavak.
#
# A kettő ORTOGONÁLIS: az `en` prompt + `hu` projekt kombináció a fő use case
# (a prompt tokenben olcsóbb, a leadandó magyar marad).
PROMPT_LANG = "hu"
PROJECT_LANG = "hu"
SUPPORTED_LANGS = ("hu", "en")

# ── A központosított SDD CI-belépői (CE13) ────────────────
# `SDD_MODE` dönti el, létrejön-e egyáltalán a `.ci/` mappa; `CI_AGENT` az az
# ágens, amit a telepítő a CI-belépőkbe BEDRÓTOZ. A keret máshol is így csinál
# (`<platform-scripts-mappa>`, a nyelvi tokenek, a modell-leosztás): ami
# build-time eldől, az nem marad futásidejű mezőként a `conventions.md`-ben
# (LG2/LG17) — egy átformázott markdown-szekció ott NÉMÁN üres értéket adna, a
# CI legdrágább pontján.
SDD_MODE = "isolated"
CI_AGENT = ""
CI_AGENT_COMMAND = ""
# A CI-ág build-time beégetett paraméterei: a fő ágens modellje és effortja
# (`models.json` → `<platform>.ci_agent`, a CLI saját azonosítója, NEM tier; `@inherit` =
# nincs kapcsoló), és az `antigravity` ág engedély-módja (`rules`: a futtató
# `settings.json`-jába összefésült szabálylista · `skip`: `--dangerously-skip-permissions`).
CI_AGENT_MODEL = ""
CI_AGENT_EFFORT = ""
CI_AGENT_PERMISSIONS = ""
SUPPORTED_CI_AGENT_PERMISSIONS = ("rules", "skip")
SUPPORTED_SDD_MODES = ("isolated", "centralized")
# ── A git-szolgáltató (a PR / MR, a pipa és a PR-komment helye) ─────────────
# Build-time dől el, mint az `SDD mode`: a telepítés nyilvántartásába (`git_provider`) és
# központosított úton a `.ci/` belépőkbe (`CI_PROVIDER`) kerül; a `00-project-setup` a
# nyilvántartásból veszi át. Üres = még nincs eldöntve (a 00 kérdez). A shell a végső értéket
# (a kapcsolóét vagy az örököltet) mindig átadja — a telepítő ág maga nem örököl.
GIT_PROVIDER = ""
SUPPORTED_GIT_PROVIDERS = ("github", "gitlab", "bitbucket-cloud", "bitbucket-server", "local")
# A központosított út csak PR-es, CI-támogatott szolgáltatóval él.
CENTRALIZED_GIT_PROVIDERS = ("github", "gitlab")
# Az `antigravity` az `agy` CLI print módja (`agy -p`, mérve 2026-10-06, agy 1.3.0:
# kijelző, TTY és stdin nélkül is fut; az IDE-bináris `antigravity chat` GUI-sessiont
# nyit, CI-ben nem használható). Saját ága van a `ci-run-skill.sh`-ban: a futtató
# `settings.json`-jába összefésült szabálylista (`--ci-agent-permissions rules`, az
# alap) vagy a teljes felmentés (`skip`), és a modell a `models.json`-ból.
# ── dokumentáció-linkek a záró és folytató üzenetekben ──────────────────────────
# A forrás a következő lépés leírását tokennel nevezi meg (oldal + horgony a `docs/`
# fában), nem teljes URL-lel: `<doc:<oldal>#<horgony>>` → a link maga; `<doc-link:
# <címke>|<oldal>#<horgony>>` → a `lang/<projekt-nyelv>/doc-link.md` mondata a linkkel
# (a mondat alakja így egy helyen változtatható). A link a TELEPÍTETT verzió
# dokumentációjára mutat (`docs_ref`: a forrás címkéje, különben a commit SHA-ja, git
# nélkül `main`), a projekt nyelvén. Az alap paraméterezhető (céges fork, tükör), és a
# teljes sablon is megadható (GitLab `/-/blob/`, Bitbucket `/src/`).
DOCS_BASE_URL = os.environ.get("ALESPEC_DOCS_BASE_URL") or "https://github.com/alerant"
DOCS_URL_TEMPLATE = ""
# A telepítő által FUTTATVA kiválasztott Python-parancs (`--python-cmd`; Windowson gyakran
# `py -3` vagy `python`, mert a `python3` ott sokszor a Store stubja). A telepített fában a
# scriptek hívás-előtagja (`python3 <scripts>/…`) erre cserélődik; a forrás nem változik.
PYTHON_CMD = "python3"
DOCS_REPO_NAME = "ale-spec"
DOCS_TEMPLATE_FIELDS = ("ref", "lang", "page", "anchor")
SUPPORTED_CI_AGENTS = ("claude-code", "cursor", "copilot", "antigravity", "command")
# A szabály alapú központosított zárás: a keret NEM fut a CI-ben, a PR körét a
# platform szabályai viszik. Nem ágens, ezért nincs a `SUPPORTED_CI_AGENTS`-ben (a teszt-mátrix
# abból épül); a `.ci/`-be csak a `README.md` kerül, a `CI_AGENT="none"` sorral.
CI_AGENT_NONE = "none"
# A telepítés módja és a shell döntései (a `--plan` kimenete alapján kérdez):
#   --plan                 csak az összevetés (mit írna felül, mi ütközik), írás nélkül
#   --uninstall            eltávolítás a fájllista alapján (`--plan`-nel csak a lista)
#   --on-modified overwrite|keep   a helyben módosított keretfájlok sorsa
#   --on-conflict skip             az ütköző (nem a keret által írt) fájlok kihagyása
MODE = "install"
PLAN_ONLY = False
ON_MODIFIED = ""
ON_CONFLICT = ""
ON_COPILOT_SETTINGS = ""      # keep | overwrite | overwrite-project | "" (a shell döntése)
COPILOT_SETTINGS_ENTRY = None  # a nyilvántartás `copilot_settings` mezője (Copilot-telepítésben)

# A `hu` a fordítás kanonikus forrás-fája, a mappanevekben viszont TELJES A
# SZIMMETRIA (LG5): mindkét nyelv prefixelt mappában él (`skills-hu` /
# `skills-en`), nincs kitüntetett, suffix nélküli fa. Az aszimmetria csendes
# hibát szülne: egy `skills/`-be írt javítás úgy nézne ki, mintha
# nyelvfüggetlen lenne.
def _lang_subdir(base, lang):
    return f"{base}-{lang}"

def skills_src_dir(src_dir):
    """A prompt-nyelv szerinti skill-forrásmappa."""
    return Path(src_dir) / "prompts" / _lang_subdir("skills", PROMPT_LANG)

# ── Gyakorló mód (`--training-mode`) ────────────────────────────────────────
# Oktatási helyszínre: a három leghosszabb validáló/elemző skill (`05-analyze`,
# `07-validate`, `validate-quick-flow`) a `skills-<nyelv>/training/` alatti, rövid változattal
# települ — ugyanazzal a névvel, frontmatterrel és INCLUDE-/token-lánccal. A nyilvántartásba
# `"training_mode": true` kerül (csak bekapcsolva); a `phase-commit.py` ebből tudja, hogy a
# ciklus fájljai elé a gyakorló figyelmeztetést kell tennie. Csak izolált módban.
TRAINING_MODE = False
# `--default-agent`: a `./alespec` nem interaktív hívásainak ágense (fejlesztőnként, a
# `.alespec-env/agent.local.env`-ben — nem követett).
DEFAULT_AGENT = ""
DEFAULT_AGENTS = ("claude", "antigravity", "codex", "copilot", "cursor")
AGENT_LOCAL_ENV = ".alespec-env/agent.local.env"
TRAINING_SKILLS = ("02-write-spec.md", "03a-write-code-plan.md", "03b-write-test-plan.md", "04-write-tasks.md",
                   "quick-flow.md", "05-analyze.md", "07-validate.md", "validate-quick-flow.md")


def skill_files(src_dir):
    """A telepítendő skill-forrásfájlok: a prompt-nyelvi mappa `*.md`-jei, gyakorló módban a
    `training/` azonos nevű fájljával cserélve. Hiányzó gyakorló fájlnál hibával megáll — nem
    telepít csendben teljes változatot."""
    base = skills_src_dir(src_dir)
    files = sorted(base.glob("*.md"))
    if not TRAINING_MODE:
        return files
    out = []
    for f in files:
        if f.name in TRAINING_SKILLS:
            alt = base / "training" / f.name
            if not alt.is_file():
                print(f"Error: training version missing: {alt.relative_to(Path(src_dir)).as_posix()}")
                sys.exit(1)
            out.append(alt)
        else:
            out.append(f)
    return out


def agents_src_dir(src_dir):
    """A prompt-nyelv szerinti agent-forrásmappa — minden platform innen dolgozik."""
    return Path(src_dir) / "prompts" / _lang_subdir("agents", PROMPT_LANG)

# Minden helper scriptet (prompts/scripts/*.py és *.sh) átmásol a cél
# scripts_dest mappába, kivéve saját magát (install-helper.py, ami csak a
# telepítő gépén fut, a célprojektben nincs rá szükség). Így új helper script
# (pl. ds22-gate-check.py, ci-run-skill.sh) hozzáadásakor nem kell mindhárom
# process_* függvényt külön bővíteni.
def copy_helper_scripts(src_dir, scripts_dest):
    scripts_src_dir = Path(src_dir) / "prompts/scripts"
    # a `*.schema.json`: a plugin-szerződés sémái (az `input.json` és a `result.json`)
    sources = (sorted(scripts_src_dir.glob("*.py")) + sorted(scripts_src_dir.glob("*.sh"))
               + sorted(scripts_src_dir.glob("*.schema.json")))
    for script_src in sources:
        # A repó-karbantartó szkriptek nem a célprojekt eszközei
        if script_src.name in ("install-helper.py", "lang-parity-check.py",
                               # a repó saját docs/en + docs/hu fájának kapuja — a
                               # célprojektben nincs ilyen fa
                               "docs-tree-check.py",
                               # a repó saját termék-szövegének kapuja — a célprojektben
                               # nincs mit őriznie
                               "product-text-check.py",
                               # elavult (LG19) — nem a célprojekt eszköze
                               "init-project.sh"):
            continue
        write_tracked(scripts_dest / script_src.name, script_src.read_bytes(),
                      executable=script_src.suffix in (".py", ".sh"))
    write_lang_keys(src_dir, scripts_dest)
    write_conventions_template(src_dir, scripts_dest)
    write_phase_close_links(src_dir, scripts_dest)
    copy_installed_plugins(src_dir, scripts_dest)
    # Az `alespec-issue.py next` ebből hozza létre a `.alespec-issues/README.md`-t, amikor
    # az első elemzés a mappát megnyitja (a telepítő a mappát előre nem hozza létre).
    readme = Path(src_dir) / "prompts" / "lang" / PROJECT_LANG / "issues-readme.md"
    if readme.is_file():
        write_tracked(scripts_dest / "issues-readme.md", readme.read_bytes())


# ── A plugin-kód: `prompts/plugins/<név>/` → `.alespec-plugins/src/<név>/` ───────
# A kód a projekté, minden ágensé közösen (nincs benne ágensfüggő rész): megosztott keretfájl, amelyet minden
# platform nyilvántartása azonos lenyomattal tart számon (`FIXED_FRAMEWORK_PATHS`). A régi helyét
# (`<scripts>/plugins/<név>/`) az újratelepítés magától kitakarítja (a régi lista már nem írt fájljai).
# A keret telepítője nem másol minden gyári plugint: az alap-pluginokat (`DEFAULT_PLUGINS`) mindig — az első
# telepítéskor és minden újratelepítéskor is, az `install-plugin` nem is távolíthatja el őket —, mellettük a
# nyilvántartások `plugins` mezőjében álló többit (frissítve; amelyiket a fejlesztő eltávolította, az nem jön
# vissza). Egy plugin kódja ellenőrzés
# (`plugin_loader.validate_code`) és önteszt (`plugin_loader.selftest`) után kerül a
# helyére; a fájljai a nyilvántartás `files` listájában (sha256), a neve és a verziója a
# `plugins` mezőben (`{név: verzió}`). A példányt (`.alespec-plugins/instance/<NN>-<név>/`) az
# `./alespec plugin setup` hozza létre — a telepítő nem.
DEFAULT_PLUGINS = ("agent", "command", "mcp", "sonar-local")
PLUGIN_SRC_REL = ".alespec-plugins/src"
INSTALLED_PLUGINS = None   # a futó telepítés `plugins` mezője: {név: verzió}
_PLUGIN_LOADER = None


def plugin_loader_module():
    """A `plugin_loader` (a forrás scriptjei mellől), angol üzenetekkel: a telepítő felülete
    angol, a betöltő `ui()` szövegei a repóban különben magyarul jönnének."""
    global _PLUGIN_LOADER
    if _PLUGIN_LOADER is None:
        here = str(Path(__file__).resolve().parent)
        if here not in sys.path:
            sys.path.insert(0, here)
        import lang_keys
        lang_keys._CACHE = lang_keys.load_keys("en")
        import plugin_loader
        _PLUGIN_LOADER = plugin_loader
    return _PLUGIN_LOADER


def factory_plugins(src_dir):
    """{név: adatlap (dict, vagy None, ha a `plugin.json` olvashatatlan)} — a forrás gyári
    pluginjai (`prompts/plugins/*/plugin.json`), név szerint rendezve."""
    root = Path(src_dir) / "prompts" / "plugins"
    out = {}
    for manifest in sorted(root.glob("*/plugin.json")) if root.is_dir() else []:
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = None
        out[manifest.parent.name] = data if isinstance(data, dict) else None
    return out


def plugin_source_files(src_dir, name):
    """{a plugin-mappán belüli út: bájtok} — a gyári plugin fájljai (`__pycache__` nélkül)."""
    root = Path(src_dir) / "prompts" / "plugins" / name
    out = {}
    for f in sorted(p for p in root.rglob("*") if p.is_file()):
        rel = f.relative_to(root)
        if "__pycache__" in rel.parts or f.suffix == ".pyc":
            continue
        out[rel.as_posix()] = f.read_bytes()
    return out


def check_plugin(src_dir, name, run_selftest=True):
    """(rendben?, verzió, figyelmeztető sor vagy hiba) — a gyári plugin ellenőrzése és
    öntesztje. A kód bukik: belső import, régi szerződés, érvénytelen önteszt-válasz,
    összeomlás, időtúllépés; a környezet miatti `FAIL_FATAL` nem bukás, a sor a figyelmeztetés
    az `instructions`-szel."""
    pl = plugin_loader_module()
    directory = Path(src_dir) / "prompts" / "plugins" / name
    try:
        code = pl.validate_code(directory, setup=True)
    except pl.PluginError as e:
        return False, None, str(e)
    if not run_selftest:
        return True, code.version, None
    ok, line = pl.selftest(directory)
    if not ok:
        return False, code.version, line
    return True, code.version, (line if line.lstrip().startswith("⚠") else None)


def copy_installed_plugins(src_dir, scripts_dest):
    """A keret telepítésének plugin-része (a `copy_helper_scripts` hívja, gyűjtés közben): a projekt
    nyilvántartásainak `plugins` mezőjében álló pluginok együtt — a kód közös, minden platformé —, és mindig az
    alap-pluginok (`DEFAULT_PLUGINS`), a `.alespec-plugins/src/`-be."""
    global INSTALLED_PLUGINS
    project = Path(scripts_dest).parent.parent
    names = set(DEFAULT_PLUGINS)
    for reg in load_registries(project).values():
        if isinstance(reg.get("plugins"), dict):
            names |= set(reg["plugins"])
    names = sorted(names)
    factory = factory_plugins(src_dir)
    installed = {}
    selftest_now = MODE == "install" and not PLAN_ONLY
    # újratelepítéskor a projekt példányai: egy kód, amelynek már van példánya, a gyári
    # alapértékekkel futó önteszt környezeti `FAIL_FATAL`-ját nem kiabálja (a példány saját
    # `check`-je a mérce), és a záró sor sem mondja rá, hogy nincs példánya
    with_instance = project_instance_codes(project)
    for name in names:
        if name not in factory:
            AFTER_INSTALL.append(lambda n=name: print(
                f"  Plugin {n}: no longer among the factory plugins — its code was removed."))
            continue
        ok, version, line = check_plugin(src_dir, name, run_selftest=selftest_now)
        if not ok:
            AFTER_INSTALL.append(lambda n=name, l=line: print(
                f"  Plugin {n}: not installed — {l}"))
            continue
        for rel, data in plugin_source_files(src_dir, name).items():
            write_tracked(project / PLUGIN_SRC_REL / name / rel, data)
        installed[name] = version
        if line and name not in with_instance:
            AFTER_INSTALL.append(lambda n=name, l=line: print(f"  Plugin {n}: {l.strip()}"))
    INSTALLED_PLUGINS = dict(sorted(installed.items()))
    bare = sorted(n for n in installed if n not in with_instance)
    if bare and selftest_now:
        AFTER_INSTALL.append(lambda: print(
            f"  Plugins (code only, no instance): {', '.join(bare)} — more with "
            "install-plugin.sh / install-plugin.ps1, instances with ./alespec plugin setup <code>"))


def _instance_configs(project):
    """A példányok `config.json`-jai: `.alespec-plugins/instance/<NN>-<név>/`, meg a régi elrendezésé
    (`.alespec-plugins/<NN>-<név>/` — azt az `./alespec` hibának jelzi)."""
    base = Path(project) / ".alespec-plugins"
    return sorted(base.glob("instance/*/config.json")) + sorted(
        c for c in base.glob("*/config.json") if c.parent.name[:2].isdigit())


def project_instance_codes(project):
    """A projekt példányainak kódnevei (`plugin`)."""
    codes = set()
    for cfg in _instance_configs(project):
        try:
            data = json.loads(cfg.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(data, dict) and isinstance(data.get("plugin"), str):
            codes.add(data["plugin"])
    return codes


# ── `prompts/ci/*.sh` → `<projekt>/.ci/` (CE13) ──────────────────────────────
# KÜLÖN másolási szabály, NEM a `prompts/scripts/` sweep része. Két oka van:
#   (a) a CI-belépőket a PIPELINE hívja, fix helyről — az nem ismerhet
#       platformfüggő útvonalat (`.claude/` · `.cursor/` · `.agents/` · …);
#   (b) a tartalmuk ÁGENS-specifikus (bedrótozott parancs), nem
#       platform-specifikus.
# A pipeline-minták nem itt élnek, hanem a repó `examples/CI-integration/` mappájában, és a
# telepítő SZÁNDÉKOSAN nem másolja őket: a projekt CI-csapata kézzel másolja ki, és utána a
# sajátjaként szerkeszti — a telepítő soha nem írja felül.
_CI_AGENT_PLACEHOLDER = re.compile(r'^(CI_AGENT=)".*"$', re.MULTILINE)
_CI_AGENT_COMMAND_PLACEHOLDER = re.compile(r'^(CI_AGENT_COMMAND_BUILTIN=)".*"$', re.MULTILINE)
# A skill-hívás paraméter-szavai (`kör-mappa:` / `round-folder:`) a PROMPT nyelvén
# élnek a telepített skillben — a `ci-run-skill.sh` ezért a prompt-nyelvet is kapja.
_CI_PROMPT_LANG_PLACEHOLDER = re.compile(r'^(CI_PROMPT_LANG=)".*"$', re.MULTILINE)
# A fő ágens modellje és effortja (minden CI-ágon), az `antigravity` ág engedély-módja.
_CI_AGENT_MODEL_PLACEHOLDER = re.compile(r'^(CI_AGENT_MODEL=)".*"$', re.MULTILINE)
_CI_AGENT_EFFORT_PLACEHOLDER = re.compile(r'^(CI_AGENT_EFFORT=)".*"$', re.MULTILINE)
_CI_AGENT_PERMISSIONS_PLACEHOLDER = re.compile(r'^(CI_AGENT_PERMISSIONS=)".*"$', re.MULTILINE)
# A git-szolgáltató — mindhárom belépőben; üresen a scriptek a futtatóból ismerik fel.
_CI_PROVIDER_PLACEHOLDER = re.compile(r'^(CI_PROVIDER=)".*"$', re.MULTILINE)


# A CI-ágens → a `models.json` szakasza; a `command` ágnak nincs (a sablon a projekté).
CI_AGENT_SECTION = {"claude-code": "claude", "cursor": "cursor", "copilot": "copilot",
                    "antigravity": "antigravity"}
# A platform → a `models.json` szakasza: a `./alespec` nem interaktív hívása minden platformon a
# szakasz `ci_agent`-jét hívja (a Codex is — a CI-ágban nincs, ezért a `CI_AGENT_SECTION`-ben nem áll).
PLATFORM_CI_SECTION = {"claude": "claude", "antigravity": "antigravity", "antigravity-legacy": "antigravity",
                       "codex": "codex", "copilot": "copilot", "cursor": "cursor"}
# A CLI-k effort-kapcsolójának értékkészlete (`--help`, mérve 2026-10-15; a Codexé a
# `model_reasoning_effort` TOML-mező dokumentált értékei).
CI_AGENT_EFFORTS = {"claude": ("low", "medium", "high", "xhigh", "max"),
                    "copilot": ("none", "minimal", "low", "medium", "high", "xhigh", "max"),
                    "cursor": ("low", "medium", "high", "xhigh", "max"),
                    "codex": ("none", "minimal", "low", "medium", "high", "xhigh")}


def ci_agent_config(models, agent):
    """A bedrótozott CI-ágens fő ágensének (modell, effort) párja a `models.json`
    `<platform>.ci_agent` bejegyzéséből. Az érték a CLI saját azonosítója, nem a subagentek
    tierje; `@inherit` (vagy üres) → nincs `--model`, `null` effort → nincs effort-kapcsoló.
    Érvénytelen értéknél a telepítés a mező nevével megáll (`exit 1`)."""
    section = CI_AGENT_SECTION.get(agent)
    if not section:
        return "", ""
    return ci_agent_values(models, section)


def ci_agent_values(models, section):
    """A `models.json` `<section>.ci_agent` (modell, effort) párja, érvényesítve (lásd fent)."""
    entry = models.get(section, {}).get("ci_agent", {})
    entry = entry if isinstance(entry, dict) else {}
    model = (entry.get("model") or "").strip()
    effort = (entry.get("effort") or "").strip() if isinstance(entry.get("effort"), str) else ""
    if model in ("@inherit", "inherit"):
        model = ""
    field = f"models.json `{section}.ci_agent"
    if section == "antigravity":
        if model in ("pro", "flash", "auto"):
            print(f"Error: the {field}.model` value is a tier ('{model}'), "
                  "not an `agy` CLI model ID (e.g. gemini-4-hydrogen-medium; see: agy models).")
            sys.exit(1)
        if effort:
            print(f"Error: the {field}.effort` value is '{effort}' — with `agy` the thinking level is part "
                  "of the model ID (-high / -medium / -low); the effort is `null`.")
            sys.exit(1)
        return model, ""
    if effort and (not model or (section == "cursor" and model == "auto")):
        print(f"Error: the {field}.effort` value is '{effort}', but the model is '{model or '@inherit'}' — "
              "without a model (and with Cursor `auto`) no effort can be given; the effort is `null`.")
        sys.exit(1)
    if effort and effort not in CI_AGENT_EFFORTS[section]:
        print(f"Error: the {field}.effort` value is invalid ('{effort}') — allowed: "
              f"{' | '.join(CI_AGENT_EFFORTS[section])}, or null.")
        sys.exit(1)
    return model, effort


def _shell_double_quoted(value):
    """Bash dupla idézőjeles literál — a négy aktív karakter escape-elve."""
    for ch in ("\\", '"', "$", "`"):
        value = value.replace(ch, "\\" + ch)
    return f'"{value}"'


CI_RULES_README = """# .ci/ — rule-based centralized cycle end

This project closes its cycles on the **centralized** path, **rule-based**: ale-spec does
**not** run on CI. The developer opens the PR with `/as-create-pr`; the rules of the git
provider take it from there (required reviewers, the project's own pipeline, the branch
policy). After the merge, `/as-finish-pr` closes the cycle on the developer machine.

This folder holds no CI entry point on purpose. It is written by the ale-spec installer
(`--sdd-mode centralized --ci-agent none`) and overwritten on reinstall — do not edit it.
`/as-project-setup` reads the mode from it (`SDD mode: centralized`). To run ale-spec on CI,
reinstall with `--ci-agent <claude-code|cursor|copilot|antigravity|command>`.

```
CI_AGENT="none"
CI_PROVIDER="{provider}"
```
"""


def copy_ci_scripts(src_dir, dest_path):
    """A `.ci/` mappa kiírása a bedrótozott ágens-paranccsal.

    `isolated` üzemmódban NEM jön létre: a `00-project-setup` kereszt-ellenőrzése
    a mappa meglétét/hiányát veti össze az `SDD mode` mezővel, tehát a hiánya
    is információ. Szabály alapú zárásnál (`--ci-agent none`) csak a `README.md`
    jön létre, belépő nélkül: a mappa léte mondja a `00`-nak, hogy a projekt
    központosított, a belépő hiánya, hogy a keret nem fut a CI-ben."""
    if SDD_MODE != "centralized":
        return
    if CI_AGENT == CI_AGENT_NONE:
        ci_dest = Path(dest_path) / ".ci"
        write_tracked(ci_dest / "README.md", CI_RULES_README.replace("{provider}", GIT_PROVIDER or ""))
        AFTER_INSTALL.append(lambda: print(f"  CI: {ci_dest} (rule-based — ale-spec does not run on CI)"))
        return
    ci_src_dir = Path(src_dir) / "prompts/ci"
    if not ci_src_dir.is_dir():
        return
    ci_dest = Path(dest_path) / ".ci"
    for script_src in sorted(ci_src_dir.glob("*.sh")):
        content = script_src.read_text(encoding="utf-8")
        content = _CI_AGENT_PLACEHOLDER.sub(
            lambda m: m.group(1) + _shell_double_quoted(CI_AGENT), content)
        content = _CI_AGENT_COMMAND_PLACEHOLDER.sub(
            lambda m: m.group(1) + _shell_double_quoted(CI_AGENT_COMMAND), content)
        content = _CI_PROMPT_LANG_PLACEHOLDER.sub(
            lambda m: m.group(1) + _shell_double_quoted(PROMPT_LANG), content)
        content = _CI_AGENT_MODEL_PLACEHOLDER.sub(
            lambda m: m.group(1) + _shell_double_quoted(CI_AGENT_MODEL), content)
        content = _CI_AGENT_EFFORT_PLACEHOLDER.sub(
            lambda m: m.group(1) + _shell_double_quoted(CI_AGENT_EFFORT), content)
        content = _CI_AGENT_PERMISSIONS_PLACEHOLDER.sub(
            lambda m: m.group(1) + _shell_double_quoted(CI_AGENT_PERMISSIONS), content)
        content = _CI_PROVIDER_PLACEHOLDER.sub(
            lambda m: m.group(1) + _shell_double_quoted(GIT_PROVIDER), content)
        write_tracked(ci_dest / script_src.name, content, executable=True)
    extra = ""
    if CI_AGENT in CI_AGENT_SECTION:
        extra = f", model: {CI_AGENT_MODEL or '(the CLI default)'}"
        if CI_AGENT_EFFORT:
            extra += f", effort: {CI_AGENT_EFFORT}"
    if CI_AGENT == "antigravity":
        extra += f", permissions: {CI_AGENT_PERMISSIONS}"
    AFTER_INSTALL.append(lambda: print(f"  CI entry points: {ci_dest} (agent: {CI_AGENT}{extra})"))


PLATFORM_CI_AGENT = {}


def _agent_name(platform):
    return "antigravity" if platform.startswith("antigravity") else platform


def check_default_agent(dest_path, platform):
    """A `--default-agent` értéke a telepítendő platform, vagy egy már telepített — különben a
    telepítés előtt megáll (`exit 1`) a telepített platformok listájával."""
    if not DEFAULT_AGENT or DEFAULT_AGENT == _agent_name(platform):
        return
    installed = sorted({_agent_name(p) for p in SCRIPTS_DIR_BY_PLATFORM
                        if (Path(dest_path) / registry_rel(p)).is_file()})
    if DEFAULT_AGENT not in installed:
        print(f"Error: --default-agent {DEFAULT_AGENT} is not installed in this project "
              f"(installed: {', '.join(installed + [_agent_name(platform)])}).")
        sys.exit(1)


def write_default_agent(dest_path, platform):
    """`--default-agent` → `.alespec-env/agent.local.env` (`ALESPEC_DEFAULT_AGENT=<platform>`);
    a fájl többi sora marad. Nélküle nem ír: a `./alespec` a meglévő választást, vagy a rögzített
    sorrend első telepített platformját hívja."""
    if not DEFAULT_AGENT or PLAN_ONLY:
        return
    path = Path(dest_path) / AGENT_LOCAL_ENV
    lines = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    lines = [ln for ln in lines if not ln.startswith("ALESPEC_DEFAULT_AGENT=")]
    lines.append(f"ALESPEC_DEFAULT_AGENT={DEFAULT_AGENT}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    AFTER_INSTALL.append(lambda: print(f"  Default agent of ./alespec: {DEFAULT_AGENT} "
                                       f"({AGENT_LOCAL_ENV}, not tracked)"))


def write_cli_entry(src_dir, dest_path):
    """A projekt parancssora a gyökérben: `alespec` (bash, futtatható) és `alespec.ps1`
    (Windows). Megosztott keretfájl (`FIXED_FRAMEWORK_PATHS`): minden platform nyilvántartja, a
    tartalma platformtól független — a burok bármely telepített platform scripts-mappáját
    megtalálja, és ott az `alespec_cli.py`-t futtatja."""
    cli_src = Path(src_dir) / "prompts" / "cli"
    write_tracked(Path(dest_path) / "alespec", (cli_src / "alespec").read_bytes(), executable=True)
    write_tracked(Path(dest_path) / "alespec.ps1", (cli_src / "alespec.ps1").read_bytes())


def write_lang_keys(src_dir, scripts_dest):
    """A `status-keys.json` PROJEKT-nyelvi szeletét a scriptek MELLÉ írja
    `lang-keys.json` néven (10.6). Ebből dolgozik a `lang_keys.py` betöltő, így a
    kapu-scriptek nyelvfüggetlenek maradnak, a hívó skillek felülete pedig nem
    változik — se flag, se helyőrző. A `lang` mező azért kerül bele, hogy utólag
    is látható legyen, milyen nyelvre telepítettek (LG2 maradék kockázat)."""
    keys = load_status_keys(src_dir)
    payload = {"lang": PROJECT_LANG}
    payload.update(keys)
    write_tracked(scripts_dest / "lang-keys.json", json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def write_conventions_template(src_dir, scripts_dest):
    """A `conventions.md` sablonja a PROJEKT nyelvén, a scriptek mellé (`conventions-template.md`): ebből
    renderel a beállítás motorja (`setup-engine.py`). A skill-hívások előtagját a motor teszi rá
    (`lang_keys.commands`), ezért a fájl platformtól független."""
    text = _read_shared_include(src_dir, "lang/00-project-setup.md#conventions-sablon")
    text = resolve_lang_tokens(text, src_dir)
    write_tracked(scripts_dest / "conventions-template.md", text.strip("\n") + "\n")

# ── Közös leírás-részletek build-time inline-olása a skillekbe (BD13/BD14) ────
# A skillek `<!-- INCLUDE:shared/<fájl> -->` markert tartalmazhatnak. Mivel a
# skillek platformonként eltérő helyre települnek, egy relatív hivatkozás
# futásidőben nem oldódna fel egységesen — ezért a telepítő a marker helyére
# a `prompts/shared-<PROMPT_LANG>/<fájl>` tartalmát ILLESZTI BE (build-time include), így a
# telepített SKILL.md önmagában teljes. A megosztott fájl elején lévő
# magyarázó HTML-kommentet (forrás-jegyzet) nem visszük át.
# ── A `<platform-scripts-mappa>` helyőrző feloldása (BD15) ────────────────────
# A skillek helper-szkripteket hívnak (`failure-counter.py`, `run-tests.py`,
# `round-log.py`, …), de a szkriptek platformonként MÁS mappába települnek.
# Ha a helyőrző a telepített SKILL.md-ben marad, az ágensnek ki kell találnia az
# útvonalat — egy gyengébb modell ilyenkor rossz helyre nyúl, vagy köröket
# pazarol a kereséssel. Ezért a telepítő a KONKRÉT, projektgyökérhez képest
# relatív útvonalra cseréli, platformonként.
SCRIPTS_DIR_BY_PLATFORM = {
    "claude": ".claude/scripts",
    "antigravity": ".agents/scripts",
    "antigravity-legacy": ".agents/scripts",
    "codex": ".codex/scripts",
    "copilot": ".github/scripts",
    "cursor": ".cursor/scripts",
}
_SCRIPTS_DIR_PLACEHOLDER = "<platform-scripts-mappa>"


def substitute_scripts_dir(content, platform):
    """A `<platform-scripts-mappa>` helyőrző cseréje a platform tényleges
    scripts-mappájára. Ismeretlen platformnál változatlanul hagyja (a skill
    szövege ilyenkor is értelmes marad)."""
    target = SCRIPTS_DIR_BY_PLATFORM.get(platform)
    if not target:
        return content
    if PYTHON_CMD != "python3":
        # a scriptek hívás-előtagja a kiválasztott parancsra (csak a keret scriptjeinek hívásán)
        content = content.replace(f"python3 {_SCRIPTS_DIR_PLACEHOLDER}/", f"{PYTHON_CMD} {_SCRIPTS_DIR_PLACEHOLDER}/")
    return content.replace(_SCRIPTS_DIR_PLACEHOLDER, target)


# A marker körüli vízszintes whitespace KÜLÖN csoportban van, mert kétféleképpen
# kell bánni vele (lásd `_marker_is_standalone`):
#   - a saját sorában álló marker esetén a behúzás és a sorvégi szóköz ELTŰNIK a
#     beillesztett blokkal együtt (ez a 8.1 óta a normál, blokk-szintű eset);
#   - a SOR KÖZEPÉN álló markernél viszont meg kell ŐRIZNI, különben a marker
#     elnyeli az előtte lévő szóközt (`A: <!-- … -->` → `A:<blokk>`). Erre a 9.4
#     kiemelésnek van szüksége: a user-facing, szó szerint kimondandó mondatok
#     jellemzően egy felsorolás-pont KÖZEPÉN állnak, körülöttük instrukcióval.
_INCLUDE_MARKER_RE = re.compile(
    r'(?P<lead>[ \t]*)<!--\s*INCLUDE:\s*(?P<path>[^\s]+?)\s*-->(?P<trail>[ \t]*)')
_shared_include_cache = {}

_lang_fallback_warned = set()

def _resolve_include_path(src_dir, rel_path):
    """A marker útvonalát fizikai fájlra oldja fel.

    - `shared/<f>`  → `prompts/shared-<PROMPT_LANG>/<f>` — a PROMPT-nyelvvel mozog (instrukciós blokk,
      a prompt-nyelvvel együtt mozog, mert a hivatkozó fa is nyelvi).
    - `lang/<f>`    → `prompts/lang/<PROJECT_LANG>/<f>` — PROJEKT-nyelvű
      blokk: kimondandó mondatok, fájlba írt sablonok, státusz-kulcsszavak.

    Ha a projekt-nyelvi változat még nem létezik (a kétnyelvűsítés fázisos),
    `hu`-ra esünk vissza **hangos figyelmeztetéssel** — a telepítés nem törik
    meg, de a vegyes nyelv nem marad csendben.
    """
    if rel_path.startswith("lang/"):
        name = rel_path[len("lang/"):]
        primary = Path(src_dir) / "prompts/lang" / PROJECT_LANG / name
        if primary.exists() or PROJECT_LANG == "hu":
            return primary
        fallback = Path(src_dir) / "prompts/lang/hu" / name
        if fallback.exists() and name not in _lang_fallback_warned:
            _lang_fallback_warned.add(name)
            print(f"  Warning: the project-language block '{name}' does not exist "
                  f"in '{PROJECT_LANG}' — the Hungarian version is installed.")
        return fallback
    if rel_path.startswith("shared/"):
        name = rel_path[len("shared/"):]
        return Path(src_dir) / "prompts" / _lang_subdir("shared", PROMPT_LANG) / name
    return Path(src_dir) / "prompts" / rel_path

_ANCHOR_LINE_RE = re.compile(r'^\s*<!--\s*ANCHOR:\s*(?P<name>\S+?)\s*-->\s*$')


def _extract_anchor_section(text, anchor, include_path):
    """A `<!-- ANCHOR:<anchor> -->` sortól a KÖVETKEZŐ `<!-- ANCHOR: -->` sorig
    (vagy a fájl végéig) tartó törzs.

    MIÉRT HTML-komment és nem `## <horgony>` címsor: a kiemelt blokkok
    túlnyomó része **artefaktum-sablon** (`conventions.md`, `plan.md`,
    `validation-report.md`, kérdés-fájlok), és ezek maguk is tele vannak `## `
    címsorral. Egy `## ` alapú határoló ezért a sablon ELSŐ saját címsoránál
    elvágná a blokkot — csendben, a hibát csak egy hiányos artefaktumban lehetne
    észrevenni. A `<!-- ANCHOR: -->` sor markdown-tartalomban nem fordul elő,
    tehát ütközésmentes határoló.

    A horgony nélküli eset (teljes fájl) és ez a két hibakezelés SZÁNDÉKOSAN
    különbözik (lásd `inline_shared_includes`):
      - nem létező FÁJL  → a marker érintetlenül marad, a telepítés nem törik;
      - létező fájl + nem létező HORGONY → `sys.exit(1)`.
    Egy user-facing mondat vagy egy fájlba írandó sablon csendes kihagyása
    súlyosabb, mint megállni: az elsőt a felhasználó azonnal látja a
    telepítés végén, a másodikat csak hetekkel később, egy hibás artefaktumban.
    """
    lines = text.split('\n')
    start = None
    for i, line in enumerate(lines):
        m = _ANCHOR_LINE_RE.match(line)
        if m and m.group('name') == anchor:
            start = i + 1
            break
    if start is None:
        print(f"Error: the anchor '{anchor}' does not exist in {include_path}.",
              file=sys.stderr)
        print("       The anchors of the language blocks: `<!-- ANCHOR:<rule-ID>-<short-name> -->`.",
              file=sys.stderr)
        sys.exit(1)
    end = len(lines)
    for i in range(start, len(lines)):
        if _ANCHOR_LINE_RE.match(lines[i]):
            end = i
            break
    return '\n'.join(lines[start:end]).strip('\n')


def _read_shared_include(src_dir, rel_path):
    """Beolvassa és cache-eli a marker által hivatkozott blokk tartalmát, a
    vezető magyarázó HTML-kommentet levágva. A cache kulcsa tartalmazza a
    projekt-nyelvet ÉS a prompt-nyelvet, mert a `lang/` markerek feloldása az
    egyiktől, a `shared/` markereké a másiktól függ.

    A marker útvonala `<fájl>#<horgony>` alakú is lehet (8.1/8.2) — ilyenkor a
    fájlnak csak a `<!-- ANCHOR:<horgony> -->` blokkja kerül be. Erre a
    projekt-nyelvi blokkoknál van szükség: fájlonként EGY nyelvi fájl, sok
    horgonnyal."""
    file_part, _, anchor = rel_path.partition('#')
    key = (str(src_dir), file_part, anchor, PROMPT_LANG, PROJECT_LANG)
    if key in _shared_include_cache:
        return _shared_include_cache[key]
    include_path = _resolve_include_path(src_dir, file_part)
    with open(include_path, 'r', encoding='utf-8') as f:
        text = f.read()
    # Vezető <!-- ... --> blokk (forrás-jegyzet) eltávolítása — de az ANCHOR
    # markert SOHA nem esszük meg (az egy horgony, nem forrás-jegyzet).
    if not _ANCHOR_LINE_RE.match(text.lstrip('\n').split('\n', 1)[0]):
        text = re.sub(r'^\s*<!--.*?-->\s*', '', text, count=1, flags=re.DOTALL)
    if anchor:
        text = _extract_anchor_section(text, anchor, include_path)
    else:
        # A teljes fájl beemelésekor a horgony-sorok kiesnek: egy blokk
        # horgonyokkal RÉSZHALMAZOKRA bontható (a fixer-wrapperek így hagyják ki
        # a kapu író fázisnak szóló pontjait), és a teljes blokkot beemelő skill
        # telepített szövege ettől bájtra változatlan marad.
        text = '\n'.join(l for l in text.split('\n')
                         if not _ANCHOR_LINE_RE.match(l)).strip('\n')
    _shared_include_cache[key] = text
    return text

# ── PROJEKT-nyelvi frontmatter: `description` + `role` (LG15/LG26) ──────────
# A frontmatterbe nem lehet INCLUDE-olni, ezért ez a két mező build-time
# BEHELYETTESÍTÉSSEL kerül be a `prompts/lang/<PROJECT_LANG>/descriptions.json`-ból.
# Miért a PROJEKT nyelve és nem a promptok nyelve: ezzel a mezővel illeszti az
# agent a FELHASZNÁLÓ kérését a skillhez/subagenthez, a felhasználó pedig a
# projekt nyelvén ír. `EN` prompt + `HU` projekt esetén tehát magyar leíró kell,
# különben kereszt-nyelvi illesztés történik — ami pont a gyenge modelleken
# romlik el. A kulcs a frontmatter `name` mezője, ami NEM fordul (LG6), tehát
# stabil. Agentnél az érték objektum: {"description": …, "role": …} — a `role`
# is illesztő-felület, sőt a markdown-agent kódút a `description`-t ebből írja.
_descriptions_cache = {}


def load_descriptions(src_dir):
    """A projekt-nyelvi leírások betöltése, cache-elve. Hiányzó nyelvi fájl
    esetén `hu` fallback hangos figyelmeztetéssel (LG12); ha a `hu` sincs meg,
    megállunk — leíró nélkül a skillek gyakorlatilag meghívhatatlanok."""
    key = (str(src_dir), PROJECT_LANG)
    if key in _descriptions_cache:
        return _descriptions_cache[key]
    path = Path(src_dir) / "prompts/lang" / PROJECT_LANG / "descriptions.json"
    if not path.exists():
        fallback = Path(src_dir) / "prompts/lang/hu/descriptions.json"
        if not fallback.exists():
            print(f"Error: neither {path} nor the Hungarian fallback exists.", file=sys.stderr)
            sys.exit(1)
        print(f"  Warning: descriptions.json does not exist in '{PROJECT_LANG}' "
              f"— the Hungarian descriptions are installed.")
        path = fallback
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    _descriptions_cache[key] = data
    return data


_FM_FIELD_RE_CACHE = {}


def _yaml_quoted(value):
    """Egysoros, idézőjelezett YAML skalár — a mai frontmatterek formája."""
    return '"' + value.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ') + '"'


def _replace_fm_field(content, field, value):
    """A frontmatter `<field>:` sorát cseréli. Csak az ELSŐ `---` blokkban
    keres, hogy a törzsben lévő azonos kezdetű sorokat ne bántsa."""
    lines = content.split('\n')
    if not lines or lines[0].strip() != '---':
        return content, False
    for i in range(1, len(lines)):
        if lines[i].strip() == '---':
            break
        if lines[i].startswith(field + ':'):
            lines[i] = f"{field}: {_yaml_quoted(value)}"
            return '\n'.join(lines), True
    return content, False


#: A forrás-frontmatter `description` (és agentnél `role`) mezőjének rögzített
#: értéke: a szöveg egyetlen helye a `lang/<L>/descriptions.json`. A sor maga
#: kell, mert a `_replace_fm_field` csak meglévő sort cserél.
DESC_MARKER = "(descriptions.json)"


def _check_no_desc_marker(content, source_name):
    """A csere után a telepített frontmatterben nem maradhat jelölő: ha maradt
    (hiányzó sor, vagy a JSON-érték maga a jelölő), a telepítés megáll."""
    lines = content.split('\n')
    if not lines or lines[0].strip() != '---':
        return
    for line in lines[1:]:
        if line.strip() == '---':
            break
        if (line.startswith('description:') or line.startswith('role:')) and DESC_MARKER in line:
            print(f"Error: in the installed frontmatter of '{source_name}' the marker was left "
                  f"in place of the description: {line.strip()}", file=sys.stderr)
            print("       The text lives in prompts/lang/<language>/descriptions.json — "
                  "fix it there, and install again.", file=sys.stderr)
            sys.exit(1)


def substitute_lang_frontmatter(content, src_dir, kind, source_name):
    content = _substitute_lang_frontmatter(content, src_dir, kind, source_name)
    _check_no_desc_marker(content, source_name)
    return content


def _substitute_lang_frontmatter(content, src_dir, kind, source_name):
    """A `description` (skill) ill. `description` + `role` (agent) mező cseréje a
    projekt-nyelvi értékre. Hiányzó kulcs → `sys.exit(1)`: leíró nélkül a skill
    nem triggerel, tehát a csendes átengedés súlyosabb, mint a megállás."""
    data = load_descriptions(src_dir)
    lines = content.split('\n')
    name = ""
    if lines and lines[0].strip() == '---':
        for line in lines[1:]:
            if line.strip() == '---':
                break
            if line.startswith('name:'):
                name = line[len('name:'):].strip().strip('"').strip("'")
                break
    if not name:
        return content  # nincs frontmatter `name` — nincs mit illeszteni
    if name not in data:
        print(f"Error: '{name}' ({source_name}) is missing from the project-language "
              f"descriptions.json.", file=sys.stderr)
        print("       Every skill and agent `name` needs a description (gate 11.4).",
              file=sys.stderr)
        sys.exit(1)
    entry = data[name]
    if kind == 'agent':
        if not isinstance(entry, dict):
            print(f"Error: the agent entry '{name}' must be an object "
                  f'({{"description": …, "role": …}}).', file=sys.stderr)
            sys.exit(1)
        content, _ = _replace_fm_field('\n'.join(lines), 'description', entry['description'])
        if entry.get('role'):
            content, _ = _replace_fm_field(content, 'role', entry['role'])
        return content
    if isinstance(entry, dict):
        entry = entry.get('description', '')
    content, _ = _replace_fm_field('\n'.join(lines), 'description', entry)
    return content


# ── PROJEKT-nyelvi helyőrző-tokenek (LG32) ─────────────────────────────────
# A `<platform-scripts-mappa>` (BD15) minta kiterjesztése. Az artefaktum-szekció
# nevek és a státusz-értékek TÚLNYOMÓ RÉSZBEN szövegközi hivatkozások az
# instrukciós szövegben (~440 hely), nem kiemelhető blokkok — INCLUDE marker
# tehát nem jó rájuk. Literálként hagyva viszont csendes kapu-bukást okoznának:
# `EN` prompt + `HU` projekt esetén az ágens angol szekciócímet írna, míg a
# kapu-scriptek a `lang-keys.json`-ból a magyart keresik.
#
# Négy családot ismerünk, a `status-keys.json` négy csoportjának megfelelően:
#   <sec:planned_changes>     → "Tervezett módosítások"   (artefaktum-szekció NEVE)
#   <field:f_status>          → "Státusz"                 (mező-/oszlopnév)
#   <status:ready_for_plan>   → "Tervezésre kész"         (státusz- vagy címke-érték)
#   <ui:mk_target_phase>      → "célfázis"                (egy script kimenetének jelölője,
#                                                          amelyet a prompt szó szerint idéz)
#
# Az `<ui:…>` azért kell, mert a scriptek a projekt nyelvén írnak (`lang_keys.ui`): a
# prompt a kimenet egy jelölőjét csak akkor ismeri fel, ha ugyanazt a szót idézi, amit a
# script a projekt nyelvén kiír — és a kettő ugyanabból a kulcsból jön.
#
# A token a CSUPASZ literált adja vissza — a `##` / `###` prefix a promptban
# marad (`## <sec:planned_changes>`). Így ugyanaz a kulcs használható `##`,
# `###` és mondat közbeni hivatkozásként is, és a prompt olvasható marad.
_LANG_TOKEN_RE = re.compile(r'<(?P<group>sec|field|status|ui):(?P<key>[a-z0-9_]+)>')
_LANG_TOKEN_GROUPS = {"sec": "sections", "field": "fields", "status": "status", "ui": "ui"}
# egy `ui` szöveg hivatkozhat egy másik kulcsra (`[[kulcs]]`, `[[sec:…]]`) — a
# `lang_keys.ui` ugyanígy bontja ki
_UI_REF_RE = re.compile(r"\[\[(?:(sec|field|status):)?([a-z0-9_]+)\]\]")
_status_keys_cache = {}


def load_status_keys(src_dir, lang=None):
    """A `prompts/lang/status-keys.json` PROJEKT-nyelvi szelete, cache-elve.
    Hiányzó nyelvi szelet → `hu` tartalék + egyszeri figyelmeztetés (LG12);
    hiányzó fájl → megállunk, mert a tokenek feloldatlanul a telepített promptba
    szivárognának, és egy gyenge modell szó szerint kiírná őket az artefaktumba.
    A `lang` a projekt nyelve helyett egy adott szeletet kér (a telepítő saját,
    mindig angol kiírásához)."""
    key = (str(src_dir), lang or PROJECT_LANG)
    if key in _status_keys_cache:
        return _status_keys_cache[key]
    path = Path(src_dir) / "prompts/lang/status-keys.json"
    if not path.exists():
        print(f"Error: {path} does not exist.", file=sys.stderr)
        sys.exit(1)
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    lang = lang or PROJECT_LANG
    if lang not in data:
        if lang not in _lang_fallback_warned:
            print(f"Warning: status-keys.json has no '{lang}' slice — "
                  f"falling back to Hungarian.", file=sys.stderr)
            _lang_fallback_warned.add(lang)
        lang = "hu"
    _status_keys_cache[key] = data[lang]
    return data[lang]


def resolve_lang_tokens(content, src_dir):
    """A `<sec:…>` / `<field:…>` / `<status:…>` / `<ui:…>` tokenek cseréje a projekt-nyelvi
    literálra. ISMERETLEN KULCS → `sys.exit(1)`, beszédes hibával: a csendes
    átengedés a telepített promptba vinné a tokent (ugyanaz a logika, mint 8.3
    és 8.6)."""
    if src_dir is None:
        return content
    keys = load_status_keys(src_dir)

    def _repl(match):
        group = _LANG_TOKEN_GROUPS[match.group('group')]
        name = match.group('key')
        try:
            value = keys[group][name]
            if group == "ui":
                value = _UI_REF_RE.sub(
                    lambda m: keys[_LANG_TOKEN_GROUPS[m.group(1) or "ui"]][m.group(2)], value)
            return value
        except KeyError:
            print(f"Error: the key of the token '{match.group(0)}' is missing from "
                  f"the '{group}' group of the '{PROJECT_LANG}' slice of "
                  f"status-keys.json.", file=sys.stderr)
            sys.exit(1)

    return _LANG_TOKEN_RE.sub(_repl, content)


_DOC_TOKEN_RE = re.compile(r"<doc:(?P<page>[\w.-]+)(?:#(?P<anchor>[^>\s|]+))?>")
_DOC_LINK_TOKEN_RE = re.compile(r"<doc-link:(?P<label>[^|>\n]+)\|(?P<page>[\w.-]+)(?:#(?P<anchor>[^>\s]+))?>")
_docs_ref_cache = {}


def docs_ref(src_dir):
    key = str(src_dir)
    if key not in _docs_ref_cache:
        _docs_ref_cache[key] = source_version(src_dir)["docs_ref"] if src_dir else "main"
    return _docs_ref_cache[key]


def doc_url(src_dir, page, anchor):
    """Egy dokumentáció-oldal (és horgony) teljes URL-je, a projekt nyelvén."""
    ref, lang = docs_ref(src_dir), PROJECT_LANG
    if DOCS_URL_TEMPLATE:
        url = DOCS_URL_TEMPLATE.format(ref=ref, lang=lang, page=page, anchor=anchor or "")
        return url[:-1] if url.endswith("#") else url
    url = f"{DOCS_BASE_URL.rstrip('/')}/{DOCS_REPO_NAME}/blob/{ref}/docs/{lang}/{page}.md"
    return url + (f"#{anchor}" if anchor else "")


def resolve_doc_tokens(content, src_dir):
    """A `<doc:…>` és `<doc-link:…>` tokenek feloldása (lásd a `DOCS_BASE_URL` fölött)."""
    if "<doc" not in content:
        return content
    def _link(m):
        sentence = _read_shared_include(src_dir, "lang/doc-link.md#doc-link").strip()
        return sentence.replace("{label}", m.group("label").strip()).replace(
            "{url}", doc_url(src_dir, m.group("page"), m.group("anchor")))
    content = _DOC_LINK_TOKEN_RE.sub(_link, content)
    return _DOC_TOKEN_RE.sub(lambda m: doc_url(src_dir, m.group("page"), m.group("anchor")), content)


def build_phase_close_links(src_dir):
    """A `phase-close.py` link-táblája: {`oldal#horgony`: {label, line}} — a záró és
    folytató sablonok `<doc-link:…>` tokenjeiből (a projekt nyelvén feloldva), és a
    `skills-and-agents` oldal minden skill-horgonyából (`<a id="as-…">`), hogy minden
    parancsnak legyen linkje. Ugyanaz a feloldó (`doc_url`, `lang/doc-link.md`), mint a
    telepített skilleké — a forrás egy hely."""
    src = Path(src_dir)
    sentence = _read_shared_include(src_dir, "lang/doc-link.md#doc-link").strip()
    links = {}

    def add(page, anchor, label):
        key = f"{page}#{anchor}" if anchor else page
        if key in links:
            return
        links[key] = {"label": label, "line": sentence.replace("{label}", label).replace(
            "{url}", doc_url(src_dir, page, anchor))}

    skill_roots = sorted(d for d in (src / "prompts").glob("skills-*") if d.is_dir())
    roots = ([src / "prompts" / "lang" / PROJECT_LANG] + skill_roots
             + [d / "training" for d in skill_roots if (d / "training").is_dir()])
    for root in roots:
        for f in sorted(root.glob("*.md")):
            for m in _DOC_LINK_TOKEN_RE.finditer(f.read_text(encoding="utf-8")):
                add(m.group("page"), m.group("anchor"), m.group("label").strip())
    index = src / "docs" / PROJECT_LANG / "skills-and-agents.md"
    if index.is_file():
        for anchor in re.findall(r'<a id="(as-[\w-]+)"></a>', index.read_text(encoding="utf-8")):
            add("skills-and-agents", anchor, f"`/{anchor}`")
    return links


def write_phase_close_links(src_dir, scripts_dest):
    links = build_phase_close_links(src_dir)
    write_tracked(Path(scripts_dest) / "phase-close-links.json",
                  json.dumps(links, ensure_ascii=False, indent=2) + "\n")


def check_no_doc_tokens(content, where):
    """A telepített skillben nem maradhat feloldatlan dokumentáció-token."""
    left = re.findall(r"<doc(?:-link)?:[^>\n]*>", content)
    if left:
        print(f"Error: unresolved documentation token in the installed skill ({where}): "
              + ", ".join(left[:3]), file=sys.stderr)
        sys.exit(1)


# ── Igény szerint betöltött blokk: `<!-- INCLUDE-ON-DEMAND:shared/<blokk>.md[#<horgony>] | <esemény> -->`
# A build-time `INCLUDE` minden blokkot a skill szövegébe épít — egy csak ritkán kellő blokk
# (javító mód, hibajavító ciklus, drift, a lezárás előtti minőségellenőrzés) így is minden
# hívásban a kontextusban ül. Ez a marker a blokkot NEM építi be: a skill feldolgozási
# láncán (beágyazott `INCLUDE`, nyelvi és doksi-tokenek, scripts-mappa, parancs-alak) külön
# fájlba írja (`<platform-mappa>/alespec-blocks/<blokk>[--<horgony>].md`, a nyilvántartásban,
# az `--uninstall` törli), a helyére pedig egy sort tesz: „Ha <esemény>: olvasd be …”.
_ON_DEMAND_RE = re.compile(
    r'<!--\s*INCLUDE-ON-DEMAND:\s*(?P<path>[^\s|]+?)\s*\|\s*(?P<event>.*?)\s*-->')
ON_DEMAND_DIR = "alespec-blocks"
_ON_DEMAND_LINE = {
    "hu": "**Ha** {event}: olvasd be a `{path}` fájlt, és aszerint dolgozz.",
    "en": "**If** {event}: read the `{path}` file, and work according to it.",
}


def on_demand_rel(platform, rel_path):
    """A blokk telepített útja a projekt gyökeréhez képest."""
    file_part, _, anchor = rel_path.partition('#')
    stem = Path(file_part).stem + (f"--{anchor}" if anchor else "")
    base = Path(SCRIPTS_DIR_BY_PLATFORM.get(platform, ".alespec")).parent
    return (base / ON_DEMAND_DIR / f"{stem}.md").as_posix()


def expand_on_demand(content, src_dir, platform, where):
    """Az igény szerinti markerek feloldása: a blokk-fájl kiírása (gyűjtés alatt) és a
    beolvasó sor. A blokk a skill-szöveg láncán megy át, tehát ugyanúgy feloldott."""
    def _repl(match):
        rel_path, event = match.group('path'), match.group('event')
        try:
            block = _read_shared_include(src_dir, rel_path)
        except OSError:
            print(f"Error: the on-demand block does not exist: {rel_path} ({where})", file=sys.stderr)
            sys.exit(1)
        block = inline_shared_includes(block, src_dir)
        block = resolve_lang_tokens(block, src_dir)
        block = resolve_doc_tokens(block, src_dir)
        check_no_doc_tokens(block, f"{where} → {rel_path}")
        block = substitute_command_prefix(substitute_scripts_dir(block, platform), platform)
        rel = on_demand_rel(platform, rel_path)
        if COLLECT_ROOT is not None:
            write_tracked(Path(COLLECT_ROOT) / rel, block.rstrip("\n") + "\n")
        return _ON_DEMAND_LINE.get(PROMPT_LANG, _ON_DEMAND_LINE["en"]).format(event=event, path=rel)
    return _ON_DEMAND_RE.sub(_repl, content)


def prepare_skill_content(skill_file, src_dir, platform):
    """MINDEN skill-transzformáció egy helyen (8.7) — a `write_markdown_skill` és a
    platform-ágak ezt hívják, hogy a lépések ne csússzanak el egymástól. Sorrend:
    projekt-nyelvi frontmatter → igény szerinti blokkok → INCLUDE-feloldás → nyelvi
    tokenek → scripts-mappa helyőrző. A token-feloldás az INCLUDE UTÁN fut, hogy a beemelt
    `lang/` és `shared/` blokkokban lévő tokenek is feloldódjanak."""
    with open(skill_file, 'r', encoding='utf-8') as f:
        content = f.read()
    if src_dir is not None:
        content = substitute_lang_frontmatter(content, src_dir, 'skill', skill_file.name)
        content = expand_on_demand(content, src_dir, platform, skill_file.name)
        content = inline_shared_includes(content, src_dir)
        content = resolve_lang_tokens(content, src_dir)
        content = resolve_doc_tokens(content, src_dir)
        check_no_doc_tokens(content, skill_file.name)
    return substitute_command_prefix(substitute_scripts_dir(content, platform), platform)


def prepare_agent_content(agent_file, src_dir, platform):
    """Ugyanaz az agent-promptokra: a `description` ÉS a `role` is projekt-nyelvi
    (LG26). Mind a négy agent-kódút ezt használja."""
    with open(agent_file, 'r', encoding='utf-8') as f:
        content = f.read()
    if src_dir is not None:
        content = substitute_lang_frontmatter(content, src_dir, 'agent', agent_file.name)
        content = inline_shared_includes(content, src_dir)
        content = resolve_lang_tokens(content, src_dir)
    return substitute_command_prefix(substitute_scripts_dir(content, platform), platform)


# ── A skill-hívás alakja platformonként ───────────────────────────────────────────
# A Codex CLI a skillt `$<név>` alakban hívja; a `/<név>`-et ismeretlen parancsnak veszi
# („Unrecognized command '/as-version'”, mérve 2026-10-12, `codex-cli` 0.147.0, interaktív
# munkamenet — a `$as-version` betöltötte a skillt). A forrás minden platformra `/as-…`-t
# ír; a Codex-ágon a telepítő a parancs-alakú előfordulást cseréli (az út, pl. `skills/as-…`,
# nem parancs). A parancsot kiíró scriptek ugyanígy döntenek (`lang_keys.commands`).
_COMMAND_RE = re.compile(r"(?<![\w./$-])/as-(?=[a-z0-9])")


def substitute_command_prefix(content, platform):
    if platform != "codex":
        return content
    return _COMMAND_RE.sub("$as-", content)


_MAX_INCLUDE_DEPTH = 5

def _marker_is_standalone(match):
    """Igaz, ha a marker (a körülötte lévő vízszintes whitespace-szel együtt) a
    saját sorát tölti ki — tehát sem előtte, sem utána nincs más tartalom a
    sorban. Csak ilyenkor szabad a whitespace-t elnyelni."""
    text = match.string
    before = text.rfind("\n", 0, match.start()) + 1
    after = text.find("\n", match.end())
    if after == -1:
        after = len(text)
    return not text[before:match.start()].strip() and not text[match.end():after].strip()

# Gyakorló telepítésbe szánt blokk: `<!-- INCLUDE-TRAINING:shared/<blokk>.md -->` — gyakorló módban
# közönséges `INCLUDE`, különben a marker (a sorával együtt) nyomtalanul eltűnik.
_TRAINING_INCLUDE_RE = re.compile(r'(?m)^[ \t]*<!--\s*INCLUDE-TRAINING:\s*(?P<path>[^\s]+?)\s*-->[ \t]*\n?')


def _training_includes(content):
    if TRAINING_MODE:
        return _TRAINING_INCLUDE_RE.sub(lambda m: f"<!-- INCLUDE:{m.group('path')} -->\n", content)
    return _TRAINING_INCLUDE_RE.sub("", content)


def inline_shared_includes(content, src_dir, _depth=0):
    """A skill törzsében lévő `<!-- INCLUDE:shared/... -->` markereket a
    hivatkozott fájl tartalmára cseréli. Ha egy marker fájlja nem található,
    a markert érintetlenül hagyja (a telepítés nem törik meg).

    A behelyezett fájl maga is tartalmazhat INCLUDE markert (BD14/b) — ezt
    rekurzívan oldjuk fel, `_MAX_INCLUDE_DEPTH` mélységig. Erre a fix-mód
    fájloknak van szüksége: a `shared/fix-mode-*.md` beemeli a hozzá tartozó
    `shared/quality-check-*.md`-t, hogy a fixer-subagent prompt önmagában
    teljes legyen, és ne kelljen a teljes fázis-skillt beolvasnia."""
    if _depth >= _MAX_INCLUDE_DEPTH:
        return content
    if _depth == 0:
        content = _training_includes(content)
    def _repl(match):
        rel_path = match.group('path')
        try:
            included = _read_shared_include(src_dir, rel_path)
        except OSError:
            return match.group(0)
        resolved = inline_shared_includes(included, src_dir, _depth + 1)
        if _marker_is_standalone(match):
            return resolved
        return match.group('lead') + resolved + match.group('trail')
    return _INCLUDE_MARKER_RE.sub(_repl, content)

# ── `@inherit` — a modell-választás ÁTENGEDÉSE a platformnak (MA1) ──────────
# A `models.json`-ban a `"model": "@inherit"` érték (és az üres/hiányzó modell) azt
# jelenti: NE írjunk `model:` mezőt a telepített agentbe. A subagent ilyenkor a
# platform alapértelmezését, illetve a HÍVÓ (szülő) ágens modelljét örökli.
#
# Miért kell külön sentinel, és miért nem elég a kulcs törlése: a törlés esetén a
# feloldás üres stringet adna, amiből `model: [effort=high]` lenne — érvénytelen
# azonosító. A Cursor az ilyet CSENDBEN a szülő modelljére cserélve nyeli le, tehát
# a hiba nem látszik, csak a viselkedésen (és a számlán). Az `auto` ugyanazt a
# viselkedést adja, de KIMONDVA.
#
# Mire jó: a Cursor Team-en a harmadik feles modellek (`claude-*`, `gpt-*`) külön,
# jóval kisebb API-keretből mennek, mint az első felesek (Auto pool). Ha minden
# subagent nevesített Claude-modellt kap, a subagent-terhelés 100%-ban az API-keretre
# esik, miközben az Auto-keret érintetlen marad. Az `auto` ezt oldja fel — a
# nevesítés lehetősége viszont megmarad, platformonként és agentenként.
# A sentinel `@`-cal kezdődik, hogy SOHA ne ütközzön valódi modell-azonosítóval.
# Konkrét eset: a Cursoron az `auto` egy VALÓDI modell ("Auto (default)", lásd
# `cursor-agent --list-models`) — ha a sentinel is `auto` lenne, a profil nem tudná
# kifejezni, hogy „a Cursor auto-routerét kérem", mert a telepítő elhagyná a mezőt.
OMIT_MODEL = "@inherit"

def is_auto_model(model):
    """Igaz, ha a modell-választást a platformra bízzuk (nincs `model:` mező)."""
    return not model or str(model).strip().lower() == OMIT_MODEL

def _build_alert(model, platform_name, effort=None):
    lines = [f"> **Recommended Model ({platform_name}):** {model}"]
    if effort is not None:
        lines.append(f"> **Recommended Effort ({platform_name}):** {effort}")
    return "> [!IMPORTANT]\n" + "\n".join(lines) + "\n\n"

# A `model` mindig injektálódik (frontmatter mező + látható alert). Az `effort`
# opcionális: ha None (pl. skilleknél, amik az orchestrátor-fő ágensek, nem
# subagentek), nem kerül be — csak az agenteknél adjuk át.
def _strip_model_field(content):
    """`auto` eset: a `model:` sort NEM írjuk ki, és ha a forrásban lenne, kivesszük.
    Alert sem kerül a törzsbe — nincs mit ajánlani."""
    parts = content.split('---')
    if len(parts) < 3:
        return content
    frontmatter, body = parts[1], '---'.join(parts[2:])
    kept = [l for l in frontmatter.splitlines() if not l.strip().startswith('model:')]
    return f"---{chr(10).join(kept)}\n---{body}"

def inject_markdown_model(content, model, platform_name, effort=None, effort_key="effort"):
    """A `model` (és az effort) a frontmatterbe. Az effort kulcsa platformfüggő: a Copilot az
    egyéni ágens effortját a `reasoning-effort` kulcsból olvassa (az `effort`-ot nem)."""
    if is_auto_model(model):
        return _strip_model_field(content)
    parts = content.split('---')
    if len(parts) >= 3:
        frontmatter = parts[1]
        body = '---'.join(parts[2:])

        # Inject model: <model> (és opcionálisan effort:) a frontmatterbe
        lines = frontmatter.splitlines()
        model_found = False
        effort_found = False
        new_lines = []
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('model:'):
                new_lines.append(f"model: {model}")
                model_found = True
            elif effort is not None and (stripped.startswith('effort:')
                                         or stripped.startswith('reasoning-effort:')):
                new_lines.append(f"{effort_key}: {effort}")
                effort_found = True
            else:
                new_lines.append(line)
        if not model_found:
            new_lines.append(f"model: {model}")
        if effort is not None and not effort_found:
            new_lines.append(f"{effort_key}: {effort}")
        new_frontmatter = '\n'.join(new_lines)

        # Also inject visual warning alert block into body
        alert = "\n" + _build_alert(model, platform_name, effort)
        return f"---{new_frontmatter}\n---{alert}{body.lstrip()}"
    else:
        # No frontmatter, construct frontmatter with model (+ effort)
        fm = f"model: {model}"
        if effort is not None:
            fm += f"\n{effort_key}: {effort}"
        alert = _build_alert(model, platform_name, effort)
        return f"---\n{fm}\n---\n{alert}{content.lstrip()}"

# Cursor Agent subagent (.cursor/agents/*.md): a szokásos model/effort + alert
# injektálás, majd a Cursor-subagent által elvárt mezők pótlása:
#   - description: az automatikus delegáláshoz KRITIKUS (a `role:` mezőből
#     származtatjuk, ha nincs külön megadva);
#   - readonly: true, ha az agent a READONLY_AGENTS allowlisten van (biztosan
#     semmit nem ír) — így Cursorban sem tud véletlenül írni.
# A Cursor NEM ismer külön `effort:` frontmatter-mezőt: a modell azonosítója
# maga hordozza a paramétereket szögletes zárójeles jelöléssel —
# `model: <model-id>[effort=high]` (több paraméter vesszővel: `[effort=high,context=300k]`).
# Ezért a models.json cursor-szekciójában MODELL-AZONOSÍTÓT kell megadni
# (`claude-opus-5`), nem megjelenített nevet („Opus 4.8"), az effortot pedig
# ide fűzzük hozzá. Érvénytelen azonosító esetén a Cursor csendben a szülő
# ágens modelljére esik vissza — a hiba nem látszik, csak a viselkedésen.
def inject_cursor_agent(content, model, effort, readonly=False):
    # `@inherit` (MA1): a modell-választást a Cursorra bízzuk — nincs `model:` mező, és
    # az effort sem kerül sehova (a Cursor az effortot a modell-azonosítóba fűzve
    # várja, tehát modell nélkül nincs hova tenni).
    model_spec = model if is_auto_model(model) else (f"{model}[effort={effort}]" if effort else model)
    injected = inject_markdown_model(content, model_spec, "Cursor")
    parts = injected.split('---')
    if len(parts) < 3:
        return injected

    frontmatter = parts[1]
    body = '---'.join(parts[2:])
    lines = frontmatter.splitlines()

    role = ""
    have_desc = False
    have_readonly = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('role:'):
            role = stripped[len('role:'):].strip().strip('"')
        elif stripped.startswith('description:'):
            have_desc = True
        elif stripped.startswith('readonly:'):
            have_readonly = True

    if not have_desc:
        lines.append(f'description: {role or "AleSpec agent"}')
    if readonly and not have_readonly:
        lines.append('readonly: true')

    return f"---{chr(10).join(lines)}\n---{body}"

# A skillek (orchestrátor fő ágensek, NEM subagentek) SZÁNDÉKOSAN nem kapnak
# modell-injektálást egyetlen platformon sem. Indok: a skill-szintű `model` mező
# NEM része az Agent Skills alap-szabványnak (az csak name/description/license/
# compatibility/metadata/allowed-tools) — Claude Code-kiterjesztés. A célplatformok
# vagy egyáltalán nem ismerik (Codex SKILL.md = csak name+description; Copilot
# SKILL.md = mérve nem hat, a skill a munkamenet modelljén fut — az `.agent.md`
# `model` mezője viszont hat; Antigravity = a `model` az AGENT mezője, nem a skillé;
# Cursor = a `model`-kiterjesztést legfeljebb részlegesen), vagy — Claude Code
# esetén — a dokumentáció ígéri, de runtime-ban NEM hat (anthropics/claude-code
# #45191, "not planned"-ként lezárva). Egy beírt skill-`model` így a legjobb
# esetben inert, a legrosszabb esetben félrevezető (nem létező képességet sugall).
# A modellváltás KIZÁRÓLAG az agentek/subagentek szintjén hat megbízhatóan (Claude
# subagent model/effort, Codex TOML model/model_reasoning_effort) — ott marad meg.
# ── Megszűnt skillek eltávolítása frissítéskor ──────────────────────────────
# A célmappák neve a skill-fájl nevéből képződik (`as-<stem>`), ezért egy átnevezett vagy megszűnt skill régi
# telepítése frissítés után is ott maradna — és a régi, már nem létező kapukkal
# hívná a scripteket. A lista KIMONDOTT: csak a keret saját, egykor telepített
# skilljei; más mappához a telepítő nem nyúl. A telepítő csak akkor jut ide, ha a
# felhasználó a meglévő telepítés felülírását jóváhagyta (vagy `--force`).
def _is_framework_skill(path):
    """A keret skillje-e (a skill-leíró `alespec` jelölést hordoz, a `description` mező
    eleje) — a Copilot utasításfájl-ellenőrzése használja."""
    target = path / "SKILL.md" if path.is_dir() else path
    try:
        return "alespec" in target.read_text(encoding="utf-8", errors="replace")[:2000]
    except OSError:
        return False


# A skill hívásának minta-argumentuma (`argument-hint`) a frontmatterben: a hívó felület a
# parancs beírásakor mutatja. Csak az olvassa, amelyik platform ismeri (mérve 2026-10-12:
# Claude Code 2.1.296 és Copilot CLI 1.0.68 igen; a Cursor Agent skill-betöltője, a Codex
# CLI és az `agy` nem) — a lista egy helyen kapcsolható. A szöveg a projekt nyelvén van
# (`lang/<L>/argument-hints.json`, a `descriptions.json` mintájára, `hu` tartalékkal).
ARGUMENT_HINT_PLATFORMS = ("claude", "copilot")
_argument_hints_cache = {}


def load_argument_hints(src_dir):
    key = (str(src_dir), PROJECT_LANG)
    if key not in _argument_hints_cache:
        path = Path(src_dir) / "prompts/lang" / PROJECT_LANG / "argument-hints.json"
        if not path.exists():
            path = Path(src_dir) / "prompts/lang/hu/argument-hints.json"
        try:
            _argument_hints_cache[key] = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            _argument_hints_cache[key] = {}
    return _argument_hints_cache[key]


def inject_argument_hint(content, src_dir, platform):
    """Az `argument-hint` sor a frontmatter `description` sora után (ha a platform olvassa,
    és a skillnek van mintája)."""
    if platform not in ARGUMENT_HINT_PLATFORMS or src_dir is None:
        return content
    m = re.search(r"^name:\s*\"?([^\"\n]+?)\"?\s*$", content, re.M)
    hint = load_argument_hints(src_dir).get(m.group(1)) if m else None
    if not hint:
        return content
    lines = content.split("\n")
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            break
        if lines[i].startswith("description:"):
            lines.insert(i + 1, f"argument-hint: {_yaml_quoted(hint)}")
            return "\n".join(lines)
    return content


def write_markdown_skill(skill_file, skills_dest, src_dir=None, platform=None):
    """Skill másolása modell-injektálás NÉLKÜL a <skills_dest>/as-<stem>/SKILL.md alá.
    Minden tartalmi transzformáció a közös `prepare_skill_content()`-ben él
    (8.7); a Claude- és a Copilot-ágon az `argument-hint` is bekerül."""
    content = inject_argument_hint(prepare_skill_content(skill_file, src_dir, platform),
                                   src_dir, platform)
    write_tracked(skills_dest / f"as-{skill_file.stem}" / "SKILL.md", content)

# ── Codex CLI (.codex/agents/*.toml + .agents/skills/) ──────────────────────
# A Codex subagentek NEM markdownok, hanem TOML-fájlok (.codex/agents/<n>.toml).
# A hivatalos spec szerint minden mező, ami a config.toml-ben él, itt is megadható;
# a `model` és a `model_reasoning_effort` NATÍVAN hat (a fájlban megadott érték
# elsőbbséget élvez a spawn-/[agents]-default/parent érték felett). A read-only
# agentek (READONLY_AGENTS) `sandbox_mode = "read-only"`-t kapnak. A markdown
# agent-prompt teljes törzse a `developer_instructions` mezőbe kerül, elé a
# szokásos "Recommended" alerttel (a modell/effort natív, de a láthatóság kedvéért
# ott is jelezzük, egységesen a többi platformmal).
#
# A skillek viszont a `.agents/skills/`-be kerülnek (as-<n>/SKILL.md): a Codex a
# PROJEKT-szintű skilleket innen olvassa — a `.codex/skills` csak legacy,
# user-szintű hely, projekt-szinten NEM található meg. Ez a mappa UGYANAZ, mint
# az Antigravity-é; a telepítő ezért kölcsönösen kizárja a két platform egyidejű
# telepítését ugyanabba a projektbe (lásd install.sh / install.ps1).

def _split_agent_markdown(content):
    """Visszaadja az agent markdown (name, role, description, body) négyesét. A
    body a frontmatter utáni teljes törzs (a --- lezárás után). A `description`
    az agent-regisztráció kanonikus mezője; ha nincs, a `role`-ra esünk vissza."""
    parts = content.split('---')
    if len(parts) >= 3:
        frontmatter = parts[1]
        body = '---'.join(parts[2:]).lstrip('\n')
        name = ""
        role = ""
        description = ""
        for line in frontmatter.splitlines():
            stripped = line.strip()
            if stripped.startswith('name:'):
                name = stripped[len('name:'):].strip().strip('"').strip("'")
            elif stripped.startswith('role:'):
                role = stripped[len('role:'):].strip().strip('"').strip("'")
            elif stripped.startswith('description:'):
                description = stripped[len('description:'):].strip().strip('"').strip("'")
        return name, role, description, body
    return "", "", "", content

def _toml_basic_string(s):
    """TOML basic (egysoros) string, escape-elve."""
    s = s.replace('\\', '\\\\').replace('"', '\\"')
    s = s.replace('\r', '').replace('\n', '\\n').replace('\t', '\\t')
    return f'"{s}"'

def _toml_multiline_string(s):
    """TOML többsoros string a hosszú törzshöz. Alapból literal ('''…'''), ami
    NEM dolgoz fel escape-eket (a markdown \\ és " karakterei érintetlenek
    maradnak); ha a törzs tartalmaz ''' szekvenciát, basic (\"\"\"…\"\"\")
    változatra esünk vissza, escape-eléssel. A nyitó delimiter utáni azonnali
    újsort a TOML lenyeli, ezért szándékosan újsorral kezdünk/zárunk."""
    if "'''" not in s:
        return "'''\n" + s + "\n'''"
    esc = s.replace('\\', '\\\\').replace('"""', '\\"\\"\\"')
    return '"""\n' + esc + '\n"""'

def _build_codex_agent_toml(name, description, model, effort, developer_instructions, readonly):
    lines = [
        f"name = {_toml_basic_string(name)}",
        f"description = {_toml_basic_string(description)}",
    ]
    if model and not is_auto_model(model):
        lines.append(f"model = {_toml_basic_string(model)}")
    if effort:
        lines.append(f"model_reasoning_effort = {_toml_basic_string(effort)}")
    if readonly:
        lines.append('sandbox_mode = "read-only"')
    lines.append(f"developer_instructions = {_toml_multiline_string(developer_instructions)}")
    return "\n".join(lines) + "\n"

def process_codex(src_dir, dest_path, models):
    dest_path = Path(dest_path)
    agents_src = agents_src_dir(src_dir)

    # 1. Agents → .codex/agents/<stem>.toml (TOML subagent formátum)
    agents_dest = dest_path / ".codex/agents"

    for agent_file in agents_src.glob("*.md"):
        stem = _agent_stem(agent_file.name)
        model = get_model(models, "codex", agent_file.name)
        effort = get_effort(models, "codex", agent_file.name)
        readonly = stem in READONLY_AGENTS

        # A subagent-promptok is kaphatnak `<!-- INCLUDE:shared/... -->` markert
        # (BD14), és a `description`/`role` a PROJEKT nyelvét követi (LG26) —
        # mindkettőt a közös prepare_agent_content() végzi.
        content = prepare_agent_content(agent_file, src_dir, "codex")

        name, role, description, body = _split_agent_markdown(content)
        agent_name = name or stem
        description = description or role or "AleSpec agent"
        developer_instructions = _build_alert(model, "Codex", effort) + body

        toml_text = _build_codex_agent_toml(
            agent_name, description, model, effort, developer_instructions, readonly
        )
        write_tracked(agents_dest / f"{stem}.toml", toml_text)

    # 2. Skills → .agents/skills/as-<name>/SKILL.md (a Codex innen olvassa)
    skills_dest = dest_path / ".agents/skills"

    for skill_file in skill_files(src_dir):
        write_markdown_skill(skill_file, skills_dest, src_dir, "codex")

    # 3. Helper scripts → .codex/scripts/
    scripts_dest = dest_path / ".codex/scripts"
    copy_helper_scripts(src_dir, scripts_dest)

# ── Google Antigravity CLI (.agents/agents/<név>/agent.md + .agents/skills/) ──
# Az `agy` a projekt `.agents/agents/` alatti ágenseit MARKDOWN formátumban tölti
# be (`agent.md`: YAML frontmatter + a prompt törzse); a régi `agent.json`-t mérve
# NEM (2026-10-06, `agy` 1.3.0: az `agent.json` ágens nem jelent meg a hívhatók
# közt, és a hívó skill orchestrátora a promptját maga gépelte újra — a nagy
# promptokat a tizedére rövidítve). A changelog szerint a Markdown-formátum az
# 1.1.6-ban jelent meg, a projekt-ágensek betöltése az 1.2.11-ben javult; ezért két
# platform-kulcs él: `antigravity` (agent.md, agy 1.2.11+) és a deprecated
# `antigravity-legacy` (agent.json, a régebbi CLI-knek).
#
# A forrás MINDKÉT sorban az `agents-<lang>/<név>.md` — ugyanaz, amiből a Claude-,
# Codex-, Copilot- és Cursor-ágens készül; külön JSON-tükör nincs.

# A frontmatter `tools:` → az Antigravity eszköz-regiszterének nevei. KIMENETI NÉV
# CSAK MÉRT REGISZTER-NÉV LEHET: egy ismeretlen név (pl. `Edit`, `Glob`) mellett az
# ágens el sem indul (`unknown component: tool "Edit" not found in registry`). A
# mérés (2026-10-06, agy 1.3.0, headless próba-ágens):
#   - `view_file`, `list_dir`, `grep_search`, `find_by_name`, `run_command`,
#     `replace_file_content`, `write_to_file` feloldódik és az ágens látja;
#   - a `find_by_name` mintára keres fájlnevet (`alpha*`), tehát a `Glob` párja;
#   - a `multi_replace_file_content` hibát nem ad, de az ágens eszközei közt NEM
#     jelenik meg — ezért kimarad (a `replace_file_content` a szerkesztő eszköz).
ANTIGRAVITY_TOOL_MAP = {
    "Read": ["view_file", "list_dir"],
    "Grep": ["grep_search"],
    "Glob": ["find_by_name"],
    "Bash": ["run_command"],
    "Edit": ["replace_file_content"],
    "Write": ["write_to_file"],
}

# A régi (`agent.json`) sor a korábbi tükrök eszköznév-készletét kapja, `Edit`/
# `Glob`-bal együtt: a régi formátumú platform regiszterét nem mértük, a kimenet
# tehát tartalmilag a korábbi telepítés. A tükrökben két ágens (`as-analyzer-exec`,
# `as-test-reviewer`) a frontmatter `Glob`-ja ellenére `Glob` nélkül állt — ezt a
# kivétel-lista őrzi, hogy a régi sor kimenete ne változzon.
ANTIGRAVITY_LEGACY_TOOL_MAP = {
    "Read": ["view_file", "list_dir"],
    "Grep": ["grep_search"],
    "Glob": ["Glob"],
    "Bash": ["run_command"],
    "Edit": ["Edit", "replace_file_content", "multi_replace_file_content"],
    "Write": ["write_to_file"],
}
_ANTIGRAVITY_LEGACY_NO_GLOB = {"as-analyzer-exec", "as-test-reviewer"}

_FM_TOOLS_RE = re.compile(r'^tools:\s*(\[.*\])\s*$', re.MULTILINE)


def _frontmatter_tools(content, source_name):
    """A frontmatter `tools:` listája (JSON-alakú egysoros lista)."""
    m = re.match(r'^---\n(.*?)\n---', content, re.DOTALL)
    t = _FM_TOOLS_RE.search(m.group(1)) if m else None
    if not t:
        print(f"Error: the frontmatter of {source_name} has no `tools:` list.",
              file=sys.stderr)
        sys.exit(1)
    return json.loads(t.group(1))


def antigravity_tools(fm_tools, source_name, legacy=False):
    """A frontmatter-eszközök Antigravity-neve, a frontmatter sorrendjében,
    ismétlés nélkül. ISMERETLEN frontmatter-eszköz → a telepítés megáll: egy
    csendben elrontott ágens drágább, mint egy megállt telepítés."""
    table = ANTIGRAVITY_LEGACY_TOOL_MAP if legacy else ANTIGRAVITY_TOOL_MAP
    out = []
    for tool in fm_tools:
        if tool not in table:
            print(f"Error: the `{tool}` tool of {source_name} has no Antigravity "
                  f"equivalent (known: {', '.join(table)}). Add it to the "
                  f"mapping, but only with a measured registry name.", file=sys.stderr)
            sys.exit(1)
        if legacy and tool == "Glob" and _agent_stem(source_name) in _ANTIGRAVITY_LEGACY_NO_GLOB:
            continue
        for name in table[tool]:
            if name not in out:
                out.append(name)
    return out


def _antigravity_agent_files(src_dir):
    return sorted(agents_src_dir(src_dir).glob("*.md"))


def process_antigravity(src_dir, dest_path, models, legacy=False):
    dest_path = Path(dest_path)

    # 1. Agents → .agents/agents/<név>/agent.md (régi sor: agent.json)
    agents_dest = dest_path / ".agents/agents"

    for agent_file in _antigravity_agent_files(src_dir):
        stem = _agent_stem(agent_file.name)
        model = get_model(models, "antigravity", agent_file.name)
        effort = get_effort(models, "antigravity", agent_file.name)
        # A `model` MODELL-TIER enum (`inherit` / `flash` / `pro`), nem modellnév:
        # egy modellnév érvénytelen, és a subagent az `inherit`-re esik vissza. Külön
        # `effort` mező nincs — az effort csak a látható ajánlásban (alert) áll.
        content = prepare_agent_content(agent_file, src_dir, "antigravity")
        name, _role, _description, body = _split_agent_markdown(content)
        name = name or stem
        # A leíró a projekt nyelvén, közvetlenül a `descriptions.json`-ból (a
        # frontmatter-sorból kiolvasva az idézőjel-escape-ek megmaradnának).
        description = load_descriptions(src_dir)[name]["description"]
        tools = antigravity_tools(_frontmatter_tools(content, agent_file.name),
                                  agent_file.name, legacy=legacy)
        agent_dest_dir = agents_dest / stem

        # A másik formátumú definíciót (sorváltás után) a fájllista takarítja el.
        if legacy:
            write_antigravity_legacy_agent(agent_dest_dir, src_dir, name, model,
                                           effort, body, tools)
            continue

        # A frontmatter: `inheritCustomizations: false` — a fixerek nem olvashatnak
        # fázis-skillt, egy örökölt skill-katalógus erre csábítana (mérve: a
        # subagent ilyenkor nem lát skillt, és MCP-szervert sem az `inheritMcp:
        # false` mellett). `hidden: false` KÖTELEZŐ: a `hidden: true` ágens
        # kimarad a hívó ágens subagent-listájából (mérve 2026-10-06), és a hívó
        # skill orchestrátora ilyenkor nem létezőnek látja, és nem hívja.
        fm = ["---", f"name: {name}", f"description: {_yaml_quoted(description)}"]
        if not is_auto_model(model):
            fm.append(f"model: {model}")
        fm.append("tools:")
        fm.extend(f"  - {t}" for t in tools)
        fm += ["inheritCustomizations: false", "inheritMcp: false", "hidden: false", "---"]
        # A törzs a Claude-ágensével azonos (ugyanaz a `prepare_agent_content`),
        # csak a modell-ajánló blokk platformja más; `@inherit` esetén nincs blokk.
        alert = "" if is_auto_model(model) else _build_alert(model, "Antigravity", effort)
        write_tracked(agent_dest_dir / "agent.md", "\n".join(fm) + "\n" + alert + body.lstrip())

    # 2. Skills → .agents/skills/as-<name>/SKILL.md
    skills_dest = dest_path / ".agents/skills"

    for skill_file in skill_files(src_dir):
        write_markdown_skill(skill_file, skills_dest, src_dir, "antigravity")

    # 3. Helper scripts → .agents/scripts/
    scripts_dest = dest_path / ".agents/scripts"
    copy_helper_scripts(src_dir, scripts_dest)


def write_antigravity_legacy_agent(agent_dest_dir, src_dir, name, model, effort, body, tools):
    """A deprecated `antigravity-legacy` sor `agent.json`-ja, a korábbi tükrök
    sémájával. A `description` a projekt-nyelvi `role` (a korábbi tükrökben ez
    állt), a `displayName` az ágens neve (nem fordítjuk, LG6)."""
    entry = load_descriptions(src_dir).get(name)
    if not isinstance(entry, dict):
        print(f"Error: '{name}' is missing from the project-language descriptions.json.",
              file=sys.stderr)
        sys.exit(1)
    # `@inherit` (MA1) → az Antigravity saját `inherit` tierje.
    data = {
        "name": name,
        "displayName": name,
        "description": entry.get("role") or entry["description"],
        "hidden": False,
        "customAgentSpec": {
            "customAgent": {
                "systemPromptSections": [{
                    "title": "Instructions",
                    "content": _build_alert(model, "Antigravity", effort) + body.strip() + "\n",
                }],
                "toolNames": tools,
            }
        },
        "model": "inherit" if is_auto_model(model) else model,
    }
    write_tracked(agent_dest_dir / "agent.json", json.dumps(data, indent=2, ensure_ascii=False))

def process_claude(src_dir, dest_path, models):
    dest_path = Path(dest_path)
    agents_src = agents_src_dir(src_dir)
    
    # 1. Process agents
    agents_dest = dest_path / ".claude/agents"
    
    for agent_file in agents_src.glob("*.md"):
        model = get_model(models, "claude", agent_file.name)
        effort = get_effort(models, "claude", agent_file.name)
        # A subagent-promptok is kaphatnak `<!-- INCLUDE:shared/... -->` markert
        # (BD14), és a `description`/`role` a PROJEKT nyelvét követi (LG26) —
        # mindkettőt a közös prepare_agent_content() végzi.
        content = prepare_agent_content(agent_file, src_dir, "claude")

        new_content = inject_markdown_model(content, model, "Claude Code", effort)

        write_tracked(agents_dest / agent_file.name, new_content)

    # 2. Process skills
    skills_dest = dest_path / ".claude/skills"
    
    for skill_file in skill_files(src_dir):
        write_markdown_skill(skill_file, skills_dest, src_dir, "claude")

    # 3. Process helper scripts
    scripts_dest = dest_path / ".claude/scripts"
    copy_helper_scripts(src_dir, scripts_dest)

# A Copilot CLI (mérve: 1.0.116) az ágens-frontmatter ismeretlen kulcsaira minden közvetlen
# ágens-indításkor figyelmeztet („unknown fields ignored: role, called_by, inputs, outputs,
# shared”). Ezek a keret saját nyilvántartása (a forrásban maradnak, a doksi-kapu onnan olvas);
# a telepített `.agent.md`-ből a Copilot-ágon kimaradnak.
COPILOT_AGENT_DROP_KEYS = ("role", "called_by", "inputs", "outputs", "shared")


def drop_frontmatter_keys(content, keys):
    """A frontmatter felső szintű `keys` kulcsai a folytatósoraikkal (behúzott sor, `- …`
    listaelem) együtt kimaradnak; a törzs változatlan."""
    if not content.startswith('---'):
        return content
    end = content.find('\n---', 3)
    if end < 0:
        return content
    head, rest = content[3:end], content[end:]
    out, skipping = [], False
    for line in head.split('\n'):
        top = line and not line[0].isspace() and not line.startswith('-')
        if top:
            key = line.split(':', 1)[0].strip()
            skipping = key in keys
        if not skipping:
            out.append(line)
    return '---' + '\n'.join(out) + rest


def process_copilot(src_dir, dest_path, models):
    dest_path = Path(dest_path)
    agents_src = agents_src_dir(src_dir)
    
    # 1. Process agents
    agents_dest = dest_path / ".github/agents"
    
    for agent_file in agents_src.glob("*.md"):
        agent_name = agent_file.stem
        model = get_model(models, "copilot", agent_file.name)
        effort = get_effort(models, "copilot", agent_file.name)

        # A subagent-promptok is kaphatnak `<!-- INCLUDE:shared/... -->` markert
        # (BD14), és a `description`/`role` a PROJEKT nyelvét követi (LG26) —
        # mindkettőt a közös prepare_agent_content() végzi.
        content = prepare_agent_content(agent_file, src_dir, "copilot")

        new_content = inject_markdown_model(content, model, "Copilot", effort,
                                            effort_key="reasoning-effort")
        new_content = drop_frontmatter_keys(new_content, COPILOT_AGENT_DROP_KEYS)

        write_tracked(agents_dest / f"{agent_name}.agent.md", new_content)
            
    # 2. Process skills → .github/skills/as-<name>/SKILL.md (Agent Skills)
    #    A CLI a skill-mappát csak a `description` mezővel indexeli, a törzs a
    #    hívásakor töltődik be; a hívás neve a frontmatter `name` mezője, a
    #    mappanév szabad — ezért ugyanaz az alak, mint a többi platformon.
    #    A régi alak (`.github/instructions/as-*.instructions.md`, `applyTo`
    #    nélkül) minden munkamenetbe statikusan betöltődött, és együtt túllépte a
    #    modellek kontextus-keretét: a CLI el sem indult.
    skills_dest = dest_path / ".github/skills"

    for skill_file in skill_files(src_dir):
        write_markdown_skill(skill_file, skills_dest, src_dir, "copilot")

    # 3. Process helper scripts
    scripts_dest = dest_path / ".github/scripts"
    copy_helper_scripts(src_dir, scripts_dest)
    # A fázisonkénti effort és a munkamenet modellje a `phase-close.py`-nak (az újraindító sor):
    # csak Copilot-telepítésben — a többi platformon a fájl hiánya a jel.
    cp = models.get("copilot", {})
    write_tracked(scripts_dest / "phase-effort.json", json.dumps(
        {"session": {"model": (cp.get("session") or {}).get("model")},
         "phase_effort": cp.get("phase_effort") or {}}, ensure_ascii=False, indent=2) + "\n")

    # 4. A telepítés utáni ellenőrzés: a Copilot nem tölt-e be statikusan keretfájlt
    #    (a fájlok kiírása után fut, a valódi telepítésben).
    def _check():
        for line in check_copilot_instructions(dest_path, copilot_instruction_list(dest_path)):
            print(line, file=sys.stderr)
    AFTER_INSTALL.append(_check)


def copilot_instruction_list(dest_path, timeout=60):
    """A `copilot instruction list` kimenete a projekt mappájában, vagy None, ha a CLI
    nem érhető el / nem futott le."""
    import shutil
    import subprocess
    exe = shutil.which("copilot")
    if not exe:
        return None
    try:
        proc = subprocess.run([exe, "instruction", "list"], capture_output=True, text=True,
                              timeout=timeout, cwd=str(dest_path))
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    return proc.stdout


COPILOT_INSTRUCTION_FROM_RE = re.compile(r"^\s*from\s+(\S.*?)\s*$")


def check_copilot_instructions(dest_path, listing):
    """A statikusan betöltött utasításfájlok között van-e keretfájl. Visszaad: a
    figyelmeztető sorok listája.

    A keret skilljei a `.github/skills/` alatt élnek; ha a Copilot mégis utasításfájlként
    tölt be keretfájlt, az minden munkamenetbe beleöntődik, és a CLI el sem indulhat —
    a telepítő ezt nem hagyhatja csendben."""
    if listing is None:
        return ["Note (Copilot): `copilot instruction list` cannot be run (the CLI is missing "
                "or not logged in) — the statically loaded instruction files cannot be checked."]
    found = []
    for line in listing.splitlines():
        m = COPILOT_INSTRUCTION_FROM_RE.match(line)
        if not m:
            continue
        path = Path(m.group(1))
        if not path.is_absolute():
            path = Path(dest_path) / path
        if path.is_file() and _is_framework_skill(path):
            found.append(m.group(1))
    if not found:
        return []
    return ["⚠️  Warning (Copilot): `copilot instruction list` lists framework files as statically "
            "loaded instructions — Copilot loads them into every session, and the CLI may not even "
            "start because the context window is exceeded. Delete them (the framework skills live "
            "under `.github/skills/`), and install again: " + ", ".join(found)]

CURSOR_MODEL_LINE_RE = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._\[\]=,-]*)\s+-\s+")


def cursor_available_models(timeout=60):
    """A `cursor-agent --list-models` azonosítói halmazként, vagy None, ha a CLI nem
    érhető el / nem futott le (pl. nincs bejelentkezve)."""
    import shutil
    import subprocess
    exe = shutil.which("cursor-agent")
    if not exe:
        return None
    try:
        proc = subprocess.run([exe, "--list-models"], capture_output=True, text=True,
                              timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None
    if proc.returncode != 0:
        return None
    ids = {m.group(1) for line in proc.stdout.splitlines()
           for m in [CURSOR_MODEL_LINE_RE.match(line.strip())] if m}
    return ids or None


def check_cursor_models(named, available):
    """A nevesített modell-azonosítók ellenőrzése. Visszaad: a figyelmeztető sorok listája.

    Érvénytelen azonosítónál a Cursor CSENDBEN mást választ — a hiba nem látszik, csak a
    viselkedésen és a számlán. Ezért a telepítés után hangosan szólunk."""
    if not named:
        return []
    if available is None:
        return ["Note (Cursor): `cursor-agent --list-models` cannot be run (the CLI is missing "
                "or not logged in) — the named model IDs cannot be checked: "
                + ", ".join(sorted(named))]
    out = []
    for model in sorted(named):
        if model not in available:
            out.append(f"⚠️  Warning (Cursor): the model ID `{model}` is NOT in the "
                       "`cursor-agent --list-models` list — Cursor then silently picks another "
                       "model. Fix it in the `cursor` block of `models.json`, and install again.")
    return out


def process_cursor(src_dir, dest_path, models):
    dest_path = Path(dest_path)
    agents_src = agents_src_dir(src_dir)

    # 1. Process agents → .cursor/agents/*.md (Cursor Agent subagent formátum,
    #    ugyanaz a szerkezet, mint Claude Code-nál: YAML frontmatter + prompt).
    agents_dest = dest_path / ".cursor/agents"

    for agent_file in agents_src.glob("*.md"):
        model = get_model(models, "cursor", agent_file.name)
        effort = get_effort(models, "cursor", agent_file.name)
        readonly = _agent_stem(agent_file.name) in READONLY_AGENTS

        # A subagent-promptok is kaphatnak `<!-- INCLUDE:shared/... -->` markert
        # (BD14), és a `description`/`role` a PROJEKT nyelvét követi (LG26) —
        # mindkettőt a közös prepare_agent_content() végzi.
        content = prepare_agent_content(agent_file, src_dir, "cursor")

        new_content = inject_cursor_agent(content, model, effort, readonly)

        write_tracked(agents_dest / agent_file.name, new_content)

    # 1/b. A nevesített (nem `auto`, nem `@inherit`) modell-azonosítók ellenőrzése a
    #      Cursor saját listájával — a hibás azonosítót a Cursor csendben lecseréli.
    named = set()
    for agent_file in agents_src.glob("*.md"):
        model = get_model(models, "cursor", agent_file.name)
        if model and not is_auto_model(model) and str(model).strip().lower() != "auto":
            named.add(str(model).split("[", 1)[0])
    def _check():
        for line in check_cursor_models(named, cursor_available_models()):
            print(line, file=sys.stderr)
    AFTER_INSTALL.append(_check)

    # 2. Process skills → .cursor/skills/as-<name>/SKILL.md (Agent Skills)
    skills_dest = dest_path / ".cursor/skills"

    for skill_file in skill_files(src_dir):
        write_markdown_skill(skill_file, skills_dest, src_dir, "cursor")

    # 3. Process helper scripts
    scripts_dest = dest_path / ".cursor/scripts"
    copy_helper_scripts(src_dir, scripts_dest)

# ── a keret fájljainak nyilvántartása: fájllista hash-sel ───────────────────────
# Minden fájlt, amely a KERETÉ (skill, subagent, script, a `.ci/` belépői, a `.alespec-*`
# README-k), a `write_tracked()` ír — a telepítés először összegyűjti őket (semmit nem ír),
# összeveti a projekt állapotával és a nyilvántartásokkal (`plan`), és csak a döntések
# után írja ki (`apply`). A platform `alespec-install.json`-ja (`"schema": 2`) a kiírt
# fájlok listáját a sha256-jukkal együtt rögzíti; ebből látszik a következő telepítéskor,
# melyik fájlt módosították helyben, melyik szűnt meg, és mi nem a kereté.
#
# Három fájlfajta van:
#   (1) a keret saját fájlja — nyilvántartva, frissíthető, törölhető;
#   (2) a projekté (`.alespec-hooks/sandbox.sh`, a titok- és beállításfájlok) — a
#       telepítő csak létrehozza, ha nincs, és nem tartja nyilván;
#   (3) közös fájl (`.claude/settings.json`, `.gitignore`) — a telepítő csak a saját
#       sorait fésüli bele, nem hash-eli, és eltávolításkor sem nyúl hozzá;
#       a `.github/copilot/settings.json` ennek egy harmadik bánásmódja: a keret két kulcsa
#       (`model`, `effortLevel`) a nyilvántartás `copilot_settings` mezőjében jelölve áll
#       (`framework` / `project` + `value`), és az eltávolítás csak a `framework`, a rögzített
#       értéket hordozó kulcsot veszi ki (a kiürült fájlt törli).

INSTALL_FILE = "alespec-install.json"
INSTALL_SCHEMA = 2

# A projekt gyökerébe írt keretfájlok rögzített útjai: a nevük a kereté, ezért egy
# nyilvántartás nélkül talált példányuk sem ütköző fájl, és több platform közösen tartja
# nyilván őket (a tartalmuk tervezetten azonos — „megosztott keretfájl”).
FIXED_FRAMEWORK_PATHS = ("alespec", "alespec.ps1",
                         ".ci/*.sh", ".alespec-env/README.md", ".alespec-secrets/README.md",
                         ".alespec-hooks/README.md", ".alespec-tls/README.md",
                         ".alespec-issues/README.md", ".alespec-requests/README.md",
                         ".alespec-plugins/README.md",
                         # a plugin-kód (`.alespec-plugins/src/<név>/…`, legfeljebb négy mappa mélyen)
                         ".alespec-plugins/src/*/*", ".alespec-plugins/src/*/*/*", ".alespec-plugins/src/*/*/*/*",
                         ".alespec-plugins/src/*/*/*/*/*",
                         ".alespec-docs/*.md", ".alespec-docs/assets/*")

# A projekt fájljai, amelyeket az eltávolítás érintetlenül hagy (a kimenet listázza őket).
PROJECT_KEPT = (".alespec-hooks", ".alespec-plugins", ".alespec-secrets", ".alespec-env",
                ".alespec-issues", ".alespec-tls", ".alespec-requests", "specs", "docs-generated")

COLLECT = None          # a gyűjtés alatt: {relatív út: (bájtok, futtatható)}
# A `--plan` összesítő sora (`PLAN …`) a standard kimenetre megy, a listák a hibakimenetre:
# a shell csak az összesítőt olvassa be, a listák közvetlenül a konzolra jutnak (a Windows
# PowerShell a beolvasott kimenet ékezeteit a konzol kódlapja szerint rontaná el).
PLAN_OUT = sys.stdout
COLLECT_ROOT = None
AFTER_INSTALL = []      # a fájlok kiírása után futó ellenőrzések és üzenetek


def write_tracked(path, content, executable=False):
    """A keret egy fájljának írása. Gyűjtés közben csak feljegyzi (a kiírás az `apply`-ban
    történik, a döntések után); gyűjtés nélkül azonnal ír."""
    data = content.encode("utf-8") if isinstance(content, str) else content
    if COLLECT is not None:
        rel = Path(os.path.relpath(os.path.abspath(path), COLLECT_ROOT)).as_posix()
        if rel.startswith("../"):
            raise SystemExit(f"Error: the installer would write outside the project: {path}")
        COLLECT[rel] = (data, executable)
        return
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    if executable:
        os.chmod(path, 0o755)


def _sha256(data):
    return hashlib.sha256(data).hexdigest()


def _file_sha256(path):
    try:
        return _sha256(Path(path).read_bytes())
    except OSError:
        return None


def is_fixed_framework_path(rel):
    return any(fnmatch.fnmatchcase(rel, pat) and rel.count("/") == pat.count("/")
               for pat in FIXED_FRAMEWORK_PATHS)


def registry_rel(platform):
    """A platform nyilvántartásának útja a projekt gyökeréhez képest."""
    return (Path(SCRIPTS_DIR_BY_PLATFORM[platform]).parent / INSTALL_FILE).as_posix()


def load_registries(dest_path):
    """A projekt minden ismert helyen álló nyilvántartása: {út: adat}. A hibás JSON
    üres (régi) nyilvántartásnak számít."""
    out = {}
    for platform in SCRIPTS_DIR_BY_PLATFORM:
        rel = registry_rel(platform)
        if rel in out:
            continue
        path = Path(dest_path) / rel
        if not path.is_file():
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            data = {}
        out[rel] = data if isinstance(data, dict) else {}
    return out


def _is_current(reg):
    return reg.get("schema") == INSTALL_SCHEMA and isinstance(reg.get("files"), dict)


def framework_folders(platform):
    """A platform keret-mappái (a régi, fájllista nélküli telepítés törlendő része)."""
    base = Path(SCRIPTS_DIR_BY_PLATFORM[platform]).parent.as_posix()
    skills = ".agents/skills" if platform == "codex" else f"{base}/skills"
    return [f"{base}/agents", skills, f"{base}/scripts", registry_rel(platform)]


# A nyilvántartás nélküli régi telepítés jele: legalább ennyi keretfájl áll már a platform
# keret-mappáiban (ágensek, skillek, scriptek), amelyet egyik nyilvántartás sem ismer. A
# nyilvántartás csak egy ideje íródik, az előtte készült telepítésnek nincs jelölője; a mért
# régi telepítés 39 ilyen fájlt hagyott. Egy-két saját, keret-nevű fájl (a projekt saját
# `as-reviewer.md`-je) a küszöb alatt marad, és ütköző fájl lesz.
LEGACY_MIN_FRAMEWORK_FILES = 5

# A régi Copilot-telepítés a skilljeit ide tette; a mappa a projekt saját instrukcióinak is
# szokásos helye, ezért csak a keret nevű, keret-jelölésű fájlok törlendők (fájlmintaként).
COPILOT_LEGACY_INSTRUCTIONS = ".github/instructions/as-*.instructions.md"


def unregistered_framework_files(dest, platform, new_files, others):
    """A telepítendő keretfájlok közül azok, amelyek már állnak a platform keret-mappáiban,
    és egyik (más platformé) mai nyilvántartás sem ismeri őket."""
    dest = Path(dest)
    folders = framework_folders(platform)[:3]
    found = []
    for rel in sorted(new_files):
        if not any(rel.startswith(f + "/") for f in folders):
            continue
        if not (dest / rel).is_file():
            continue
        if any(rel in reg["files"] for reg in others.values()):
            continue
        found.append(rel)
    return found


def legacy_removal(dest, platform, others):
    """A régi telepítés törlendő részei és a más platformmal közös mappák:
    (törlendők, [(mappa, [platform, …])]). Egy keret-mappa, amelynek fájljait egy másik platform
    mai nyilvántartása is ismeri, nem törlendő — a telepítő élő telepítés törlését nem kéri."""
    dest = Path(dest)
    remove, shared = [], []
    for folder in framework_folders(platform):
        if not (dest / folder).exists():
            continue
        owners = sorted({reg.get("platform") or reg_rel for reg_rel, reg in others.items()
                         if any(rel.startswith(folder + "/") for rel in reg["files"])})
        if owners:
            shared.append((folder, owners))
        else:
            remove.append(folder)
    if platform == "copilot":
        instructions = dest / Path(COPILOT_LEGACY_INSTRUCTIONS).parent
        if any(_is_framework_skill(f) for f in instructions.glob(Path(COPILOT_LEGACY_INSTRUCTIONS).name)):
            remove.append(COPILOT_LEGACY_INSTRUCTIONS)
    return remove, shared


def project_root(dest):
    """A célprojekt abszolút útja a kiíráshoz — a shell `cd … && pwd` alakja (a szimbolikus
    linket nem oldja fel), hogy a sor a felhasználó által megadott mappát mutassa."""
    return os.path.abspath(dest)


def print_project(dest):
    """A célprojekt sora — minden olyan kimenet előtt, amely a projekt fájljait sorolja,
    hogy a felhasználó lássa, melyik mappát nézte a telepítő."""
    print(f"  Project: {project_root(dest)}")


def print_legacy_removal(dest, plan):
    """A régi telepítés teendője: a törlendők (abszolút úttal, másolható alakban), a
    figyelmeztetés és a közös mappák sora."""
    root = project_root(dest)
    for folder in plan["legacy_folders"]:
        print(f"    - {root}/{folder}")
    print("  If these folders also hold skills or agents of the project, save them "
          "first.")
    for folder, owners in plan["legacy_shared"]:
        print(f"  {root}/{folder} also belongs to another installed platform ({', '.join(owners)}) — "
              "do not delete it.")


def compute_plan(dest_path, platform, new_files):
    """Az összevetés eredménye — írás nélkül.

    Egy célfájl a KERETÉ, ha a saját vagy bármely más platform nyilvántartásában szerepel,
    vagy rögzített keret-útvonal; minden más létező célfájl ütköző. Régi telepítés (`legacy`)
    két alakban: van nyilvántartás, de fájllista nélkül; vagy nincs nyilvántartás, de a keret
    mappáiban legalább `LEGACY_MIN_FRAMEWORK_FILES` keretfájl áll, amelyet más nyilvántartás
    sem ismer — ilyenkor a terv a törlendőket sorolja, és semmit nem ír. Egy nyilvántartott fájl
    változatlan, ha a hash-e bármelyik nyilvántartás hash-ével egyezik; különben módosított.
    A saját régi lista olyan fájlja, amelyet az új telepítés már nem ír, törlendő (ha
    változatlan), elárvult (ha módosított), vagy csak kikerül a listából (ha egy másik
    platform is nyilvántartja)."""
    dest = Path(dest_path)
    own_rel = registry_rel(platform)
    regs = load_registries(dest)
    own = regs.pop(own_rel, None)
    plan = {"legacy": False, "legacy_reason": None, "legacy_count": 0, "legacy_folders": [],
            "legacy_shared": [], "new": [], "write": [], "modified": [],
            "conflicts": [], "remove": [], "orphaned": [], "drop": [],
            "own_files": {}, "others": {}}
    others = {rel: reg for rel, reg in regs.items() if _is_current(reg)}
    if own is not None and not _is_current(own):
        plan["legacy"], plan["legacy_reason"] = True, "no-files"
    elif own is None:
        found = unregistered_framework_files(dest, platform, new_files, others)
        if len(found) >= LEGACY_MIN_FRAMEWORK_FILES:
            plan["legacy"], plan["legacy_reason"] = True, "no-registry"
            plan["legacy_count"] = len(found)
    if plan["legacy"]:
        plan["legacy_folders"], plan["legacy_shared"] = legacy_removal(dest, platform, others)
        return plan
    own_files = dict((own or {}).get("files", {}))
    plan["own_files"], plan["others"] = own_files, others

    def hashes(rel):
        found = {own_files[rel]} if rel in own_files else set()
        for reg in others.values():
            if rel in reg["files"]:
                found.add(reg["files"][rel])
        return found

    for rel in sorted(new_files):
        target = dest / rel
        if not target.exists() and not target.is_symlink():
            plan["new"].append(rel)
            continue
        if not target.is_file():
            plan["conflicts"].append(rel)
            continue
        known = hashes(rel)
        if known:
            (plan["write"] if _file_sha256(target) in known else plan["modified"]).append(rel)
        elif is_fixed_framework_path(rel):
            plan["write"].append(rel)
        else:
            plan["conflicts"].append(rel)

    for rel in sorted(set(own_files) - set(new_files)):
        target = dest / rel
        if not target.is_file() or any(rel in reg["files"] for reg in others.values()):
            plan["drop"].append(rel)
        elif _file_sha256(target) == own_files[rel]:
            plan["remove"].append(rel)
        else:
            plan["orphaned"].append(rel)
    return plan


def _prune_empty_dirs(dest, rel):
    """A törölt fájl üresen maradt szülő-mappái (a projekt gyökeréig, azt nem)."""
    parent = (Path(dest) / rel).parent
    root = Path(dest)
    while parent != root and root in parent.parents:
        try:
            parent.rmdir()
        except OSError:
            return
        parent = parent.parent


def _print_list(title, items):
    if items:
        print(f"  {title} ({len(items)}):")
        for rel in items:
            print(f"    - {rel}")


# ── A Copilot munkamenet-beállítása: `.github/copilot/settings.json` ─────────────
# A harmadik bánásmód (lásd lent, „Három fájlfajta”): a fájl a projekté, a telepítő csak a
# keret két kulcsát fésüli bele (`model`, `effortLevel` — a `models.json` `copilot.session`
# értéke), és a nyilvántartás `copilot_settings` mezőjében jelöli, ki az értékük gazdája:
# `framework` (a keret írta, `value` = a beírt érték) vagy `project` (a projekt egy kérdésre
# tudatosan megtartotta a sajátját). A `project` kulcsot a `--force` sem írja felül; az
# eltávolítás csak a `framework` kulcsot veszi ki, ha még a rögzített értéket hordozza.
COPILOT_SETTINGS_REL = ".github/copilot/settings.json"
COPILOT_SETTINGS_KEYS = (("model", "model"), ("effortLevel", "effort"))


def copilot_desired(models):
    sess = (models.get("copilot") or {}).get("session") or {}
    return {key: sess.get(src) for key, src in COPILOT_SETTINGS_KEYS if sess.get(src)}


def _read_copilot_settings(dest):
    path = Path(dest) / COPILOT_SETTINGS_REL
    if not path.is_file():
        return {}, True
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return (data if isinstance(data, dict) else {}), isinstance(data, dict)
    except ValueError:
        return {}, False


def copilot_settings_plan(dest, models, own_registry):
    """{"differ": [(kulcs, mostani, keret)], "project": [(…)]} — az eltérő, nem `project`
    és az eltérő, a projekt által megtartott kulcsok."""
    desired = copilot_desired(models)
    data, _ok = _read_copilot_settings(dest)
    marks = (own_registry or {}).get("copilot_settings") or {}
    out = {"differ": [], "project": []}
    for key, want in desired.items():
        cur = data.get(key)
        if cur is None or cur == want:
            continue
        entry = marks.get(key) or {}
        if entry.get("state") == "framework" and cur == entry.get("value"):
            continue                   # a keret korábbi értéke: kérdés nélkül frissül
        out["project" if entry.get("state") == "project" else "differ"].append((key, cur, want))
    return out


def apply_copilot_settings(dest, models, own_registry, decision):
    """A két kulcs fésülése a döntés szerint; visszaadja a nyilvántartás új jelzőit."""
    desired = copilot_desired(models)
    path = Path(dest) / COPILOT_SETTINGS_REL
    data, ok = _read_copilot_settings(dest)
    if not ok:
        print(f"  Warning: {COPILOT_SETTINGS_REL} is not valid JSON — the session model was "
              "not written into it (the file was left untouched).", file=sys.stderr)
        return (own_registry or {}).get("copilot_settings")
    marks = dict((own_registry or {}).get("copilot_settings") or {})
    new = {}
    changed = False
    for key, want in desired.items():
        cur = data.get(key)
        entry = marks.get(key) or {}
        state = entry.get("state")
        if cur is None or cur == want or (state == "framework" and cur == entry.get("value")):
            if cur != want:
                data[key], changed = want, True
            new[key] = {"state": "framework", "value": want}
        elif state == "project" and decision != "overwrite-project":
            new[key] = {"state": "project", "value": cur}
            print(f"  Kept (the project kept it earlier): {COPILOT_SETTINGS_REL} "
                  f"{key} = {cur!r} (the framework value: {want!r}; to overwrite: --on-copilot-settings overwrite)")
        elif decision in ("overwrite", "overwrite-project"):
            data[key], changed = want, True
            new[key] = {"state": "framework", "value": want}
            print(f"  Overwritten: {COPILOT_SETTINGS_REL} {key} = {want!r} (the old value: {cur!r})")
        elif decision == "keep":
            new[key] = {"state": "project", "value": cur}
            print(f"  Kept (permanently): {COPILOT_SETTINGS_REL} {key} = {cur!r} (the framework value: {want!r})")
        else:
            if entry:
                new[key] = entry               # kézzel átírt keret-kulcs: a jelző marad
            print(f"  Warning: kept (unmarked): {COPILOT_SETTINGS_REL} {key} = {cur!r} — the framework "
                  f"value is {want!r}; the next --force sets it to the framework value.", file=sys.stderr)
    if changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return new or None


def uninstall_copilot_settings(dest, own_registry, plan_only):
    """Az eltávolítás: csak a `framework` állapotú, a rögzített értéket hordozó kulcs megy ki;
    a kiürült fájl törlődik. Visszaad: ([kivett kulcs], [megmaradó kulcs])."""
    marks = (own_registry or {}).get("copilot_settings") or {}
    data, ok = _read_copilot_settings(dest)
    if not marks or not ok or not data:
        return [], []
    out, kept = [], []
    for key, entry in marks.items():
        if key not in data:
            continue
        if entry.get("state") == "framework" and data.get(key) == entry.get("value"):
            out.append(key)
        else:
            kept.append(key)
    if not plan_only and out:
        for key in out:
            data.pop(key, None)
        path = Path(dest) / COPILOT_SETTINGS_REL
        if data:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        else:
            path.unlink()
            _prune_empty_dirs(Path(dest), COPILOT_SETTINGS_REL)
    return out, kept


def print_plan(dest, plan, platform, copilot=None):
    """A terv emberi alakja, és az utolsó sorban a shellnek szóló összesítő. Ha listát ír ki,
    a projekt sorával kezdi."""
    copilot = copilot or {"differ": [], "project": []}
    if plan["legacy"] or any(plan[k] for k in ("modified", "conflicts", "orphaned")) \
            or copilot["differ"] or copilot["project"]:
        print_project(dest)
    if plan["legacy"]:
        if plan["legacy_reason"] == "no-registry":
            print(f"  Old installation: the platform has no registry, but its framework folders hold "
                  f"{plan['legacy_count']} framework files — an installation from before the file list, so "
                  "it cannot be seen which file you modified locally.")
        else:
            print("  Old installation: the platform registry has no file list, so it cannot "
                  "be seen which file you modified locally.")
        print("  Delete the framework folders, and install again (the project files — specs/, "
              ".alespec-* — are left untouched):")
        print_legacy_removal(dest, plan)
    else:
        _print_list("Locally modified framework files", plan["modified"])
        _print_list("Conflicting files — not installed by the framework", plan["conflicts"])
        _print_list("Orphaned, locally modified framework files (removed from the source; "
                    "they stay, the framework no longer tracks them)", plan["orphaned"])
    _print_list(f"Different Copilot model in {COPILOT_SETTINGS_REL} (current → the framework value)",
                [f"{k}: {c!r} → {w!r}" for k, c, w in copilot["differ"]])
    _print_list(f"Copilot model kept earlier by the project ({COPILOT_SETTINGS_REL}; "
                "not overwritten even by --force)", [f"{k}: {c!r} (the framework value: {w!r})" for k, c, w in copilot["project"]])
    print(f"PLAN legacy={int(plan['legacy'])} modified={len(plan['modified'])} "
          f"conflicts={len(plan['conflicts'])} orphaned={len(plan['orphaned'])} "
          f"remove={len(plan['remove'])} copilot_settings={len(copilot['differ'])} "
          f"copilot_project={len(copilot['project'])}", file=PLAN_OUT, flush=True)


def apply_plan(dest_path, platform, new_files, plan, on_modified, on_conflict):
    """A döntések szerinti kiírás és takarítás; visszaadja a saját új fájllistát és a
    kihagyott (ütköző) fájlokat. A többi nyilvántartást is frissíti: a megosztott
    keretfájl hash-ét átírja, a más platform listájában álló egyéb felülírt utat kiveszi."""
    dest = Path(dest_path)
    if plan["legacy"]:
        raise SystemExit("Error: old installation (without a file list) — run --plan first.")
    if plan["conflicts"] and on_conflict != "skip":
        raise SystemExit("Error: conflicting files — the installer does not overwrite files of the project.")
    if plan["modified"] and on_modified not in ("overwrite", "keep"):
        raise SystemExit("Error: locally modified framework files — not overwritten without a decision.")
    skip = set(plan["conflicts"])
    if on_modified == "keep":
        skip |= set(plan["modified"])
    own_new = {}
    for rel in sorted(new_files):
        if rel in skip:
            continue
        data, executable = new_files[rel]
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        if executable:
            os.chmod(target, 0o755)
        own_new[rel] = _sha256(data)
    if on_modified == "overwrite":
        for rel in plan["modified"]:
            print(f"  Overwritten (locally modified framework file): {rel}")
    else:
        for rel in plan["modified"]:
            print(f"  Kept (locally modified framework file): {rel}")
            if rel in plan["own_files"]:
                own_new[rel] = plan["own_files"][rel]
    for rel in plan["remove"]:
        (dest / rel).unlink()
        _prune_empty_dirs(dest, rel)
        print(f"  Removed (framework file no longer in the source): {rel}")
    for rel in plan["orphaned"]:
        print(f"  ⚠ Orphaned, locally modified framework file — it stays, the framework no longer "
              f"tracks it: {rel}")
    if plan["conflicts"]:
        print("  Skipped (files of the project, the framework did not overwrite them): "
              + ", ".join(plan["conflicts"]))

    changed_shared = set()
    for reg_rel, reg in plan["others"].items():
        files, touched = reg["files"], False
        for rel, digest in own_new.items():
            if rel not in files or rel in plan["modified"] and on_modified == "keep":
                continue
            if is_fixed_framework_path(rel):
                if files[rel] != digest:
                    files[rel] = digest
                    touched = True
                    changed_shared.add(rel)
            else:
                # a másik platform fájlja ezentúl ennek a telepítésnek a tartalma: kikerül a
                # listájából (az eltávolítása nem törli), és a `displaced` listája jelzi, hogy
                # hiányzik nála (`--verify`); a saját újratelepítése visszahozza
                del files[rel]
                displaced = reg.setdefault("displaced", [])
                if rel not in displaced:
                    displaced.append(rel)
                touched = True
                print(f"  {rel}: removed from the list of {reg_rel} (this installation overwrote it)")
        if touched:
            (dest / reg_rel).write_text(json.dumps(reg, ensure_ascii=False, indent=2) + "\n",
                                        encoding="utf-8")
    for rel in sorted(changed_shared):
        print(f"  Shared framework file with new content (also updated in the registries "
              f"of the other platforms): {rel}")
    return own_new


def uninstall(dest_path, platform, plan_only, new_files=None):
    """A platform eltávolítása a fájllista alapján. A változatlan keretfájlok törlődnek
    (amelyiket egy másik platform is nyilvántartja, az nem), az üresen maradt mappáikkal
    és végül a nyilvántartással; a módosított keretfájl és a projekt fájljai maradnak.
    Nyilvántartás nélkül a `new_files` (a gyűjtés, írás nélkül) dönti el, régi telepítés
    áll-e a projektben (`unregistered_framework_files`), vagy nincs mit eltávolítani."""
    dest = Path(dest_path)
    own_rel = registry_rel(platform)
    regs = load_registries(dest)
    own = regs.pop(own_rel, None)
    current = {rel: reg for rel, reg in regs.items() if _is_current(reg)}
    if own is None:
        found = unregistered_framework_files(dest, platform, new_files or {}, current)
        if len(found) < LEGACY_MIN_FRAMEWORK_FILES:
            print(f"  There is no ale-spec installation for this platform in the project "
                  f"{project_root(dest)} (no {own_rel}).")
            print("PLAN missing=1 legacy=0 remove=0 kept=0", file=PLAN_OUT, flush=True)
            return
        print_project(dest)
        print(f"  Old installation: the platform has no registry, but its framework folders hold "
              f"{len(found)} framework files, so it cannot be seen what belongs to the framework. "
              "Delete the framework folders by hand:")
    elif not _is_current(own):
        print_project(dest)
        print("  Old installation: the registry has no file list, so it cannot be seen what "
              "belongs to the framework. Delete the framework folders by hand:")
    if own is None or not _is_current(own):
        folders, shared = legacy_removal(dest, platform, current)
        print_legacy_removal(dest, {"legacy_folders": folders, "legacy_shared": shared})
        print("PLAN missing=0 legacy=1 remove=0 kept=0", file=PLAN_OUT, flush=True)
        return
    others = list(current.values())
    cs_out, cs_kept = (uninstall_copilot_settings(dest, own, True) if platform == "copilot"
                       else ([], []))
    remove, modified, shared = [], [], []
    for rel, digest in sorted(own["files"].items()):
        target = dest / rel
        if not target.is_file():
            continue
        if any(rel in reg["files"] for reg in others):
            shared.append(rel)
        elif _file_sha256(target) == digest:
            remove.append(rel)
        else:
            modified.append(rel)
    def kept_project():
        # a projekt mappái, amelyekben a törlés után is marad valami (a csak keret-README-t
        # tartó, kiürülő mappa a törléssel együtt eltűnik)
        out = []
        for folder in PROJECT_KEPT:
            root = dest / folder
            if root.is_dir() and any(f.is_file() and f.relative_to(dest).as_posix() not in remove
                                     for f in root.rglob("*")):
                out.append(folder)
        return out
    if plan_only:
        print_project(dest)
        _print_list("To be deleted (unchanged framework file)", remove)
        _print_list("Stays — locally modified framework file", modified)
        _print_list("Stays — another platform also tracks it", shared)
        _print_list("Stays — files of the project", kept_project())
        print("  Stays: the framework lines of .gitignore and .claude/settings.json (the ban on "
              "reading secrets) — they protect the remaining .alespec-secrets/.")
        _print_list(f"To be removed from {COPILOT_SETTINGS_REL} (the framework value)", cs_out)
        _print_list(f"Stays in {COPILOT_SETTINGS_REL} (the project value)", cs_kept)
        print(f"PLAN missing=0 legacy=0 remove={len(remove)} kept={len(modified) + len(shared)}",
              file=PLAN_OUT, flush=True)
        return
    kept = kept_project()
    if platform == "copilot":
        uninstall_copilot_settings(dest, own, False)
    for rel in remove:
        (dest / rel).unlink()
        _prune_empty_dirs(dest, rel)
    (dest / own_rel).unlink()
    _prune_empty_dirs(dest, own_rel)
    print_project(dest)
    print(f"  Removed: {len(remove)} framework files and {own_rel}.")
    _print_list("Kept — locally modified framework file", modified)
    _print_list("Kept — another platform also tracks it", shared)
    _print_list("Kept — files of the project", kept)
    _print_list(f"Removed from {COPILOT_SETTINGS_REL} (the framework value)", cs_out)
    _print_list(f"Kept in {COPILOT_SETTINGS_REL} (the project value)", cs_kept)


def source_url(src_dir):
    """A forrás `origin` címe a felhasználói rész (`user[:pass]@`) nélkül — a nyilvántartás
    commitolódhat, hitelesítő adat nem kerülhet bele. Cím nélkül None."""
    url = _git_out(src_dir, "remote", "get-url", "origin")
    if not url:
        return None
    return re.sub(r"^([a-zA-Z][a-zA-Z0-9+.-]*://)[^/@]*@", r"\1", url)


# ── a telepítés adatfájlja: `<platform-mappa>/alespec-install.json` ──────────────
# Melyik ale-spec állapot van telepítve: a forrás-repó ága, commitja, `dirty`-je, és a
# verzió — kiadásnál a `v*` címke, minden más telepítésnél snapshot: a legközelebbi címkéhez
# mért `git describe` alak (`snapshot: true`).
# Platformonként külön fájl, minden telepítéskor felülírva: ugyanabban a projektben a
# különböző ágensek más-más verzióból lehetnek telepítve. A forrás helyi útvonala nem
# kerül bele. Az `alespec-version.py` (az `as-version` skill) ebből olvas.


def _git_out(src_dir, *args):
    import subprocess
    try:
        r = subprocess.run(["git", "-C", str(src_dir), *args], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    return r.stdout.strip() if r.returncode == 0 else None


def archive_version(src_dir):
    """A `VERSION` fájl `git describe` alakja, vagy `unknown` (kitöltetlen helyőrző, nincs fájl)."""
    try:
        text = (Path(src_dir) / "VERSION").read_text(encoding="utf-8").strip()
    except OSError:
        return "unknown"
    if not text or "$Format" in text or "%(" in text:
        return "unknown"
    return text.split()[0]


def source_version(src_dir):
    """A forrás-repó állapota: {source, branch, commit, dirty, version, snapshot,
    base_version, commits_since, docs_ref}.

    Kiadás (`snapshot: false`): a HEAD pontosan egy `v*` címkén áll, és a forrás tiszta —
    a `version` maga a címke. Minden más telepítés snapshot (`snapshot: true`): a `version`
    a legközelebbi `v*` címkéhez mért `git describe --long` alak (`v1.0.0-27-g350e898` =
    a `v1.0.0` után 27 committal); elérhető címke nélkül `untagged-<commit>`.

    Git nélküli forrásnál (zip, `git archive`) a `VERSION` fájlból: a `git archive` a
    `$Format:%(describe)$` helyőrzőt a `git describe` alakjára cseréli (`.gitattributes`
    `export-subst`); kitöltetlen helyőrzőnél vagy a fájl nélkül `unknown`. A verzió így
    sosem `null`."""
    if _git_out(src_dir, "rev-parse", "--is-inside-work-tree") != "true":
        version = archive_version(src_dir)
        m = re.match(r"^(.+)-(\d+)-g([0-9a-f]+)$", version)
        tagged = version != "unknown" and not m
        return {"source": "no-git", "branch": None, "commit": None, "dirty": None,
                "version": version, "snapshot": not tagged,
                "base_version": m.group(1) if m else None,
                "commits_since": int(m.group(2)) if m else None,
                "docs_ref": version if tagged else "main"}
    commit = _git_out(src_dir, "rev-parse", "HEAD")
    branch = _git_out(src_dir, "rev-parse", "--abbrev-ref", "HEAD")
    branch = None if branch in (None, "HEAD") else branch
    dirty = bool(_git_out(src_dir, "status", "--porcelain", "--untracked-files=no"))
    tag = _git_out(src_dir, "describe", "--tags", "--exact-match", "--match", "v[0-9]*", "HEAD")
    described = _git_out(src_dir, "describe", "--tags", "--long", "--abbrev=7", "--match", "v[0-9]*", "HEAD")
    m = re.match(r"^(.+)-(\d+)-g([0-9a-f]+)$", described or "")
    base, since = (m.group(1), int(m.group(2))) if m else (None, None)
    if tag and not dirty:
        version, snapshot = tag, False
    elif m:
        version, snapshot = described, True
    else:
        version, snapshot = f"untagged-{(commit or '')[:7]}", True
    return {"source": "git", "branch": branch, "commit": commit, "dirty": dirty,
            "version": version, "snapshot": snapshot, "base_version": base, "commits_since": since,
            "docs_ref": tag or commit or "main"}


def write_install_info(src_dir, dest_path, platform, files):
    """Az `alespec-install.json` megírása a platform mappájába (`"schema": 2`, a kiírt
    keretfájlok listája hash-sel); visszaadja az adatot."""
    from datetime import datetime, timezone
    info = source_version(src_dir)
    info.update({
        "schema": INSTALL_SCHEMA,
        "source_url": source_url(src_dir),
        "files": dict(sorted(files.items())),
        "installed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "platform": platform,
        "prompt_lang": PROMPT_LANG,
        "project_lang": PROJECT_LANG,
        "docs_base_url": DOCS_BASE_URL,
        "copilot_settings": COPILOT_SETTINGS_ENTRY,
        "git_provider": GIT_PROVIDER,
        "plugins": dict(INSTALLED_PLUGINS or {}),
        "training_mode": TRAINING_MODE,
        "ci_agent": PLATFORM_CI_AGENT,
    })
    # a `copilot_settings` és a `git_provider` csak értékkel kerül be: a `git_provider` hiánya
    # azt jelenti, hogy a szolgáltató még nincs eldöntve (a 00 kérdez)
    ordered = {k: info[k] for k in ("schema", "branch", "commit", "dirty", "version", "snapshot",
                                    "base_version", "commits_since", "source", "source_url",
                                    "installed_at", "platform", "prompt_lang", "project_lang",
                                    "git_provider", "docs_base_url", "docs_ref", "copilot_settings",
                                    "training_mode", "ci_agent", "plugins", "files")
               if k not in ("copilot_settings", "git_provider", "training_mode") or info.get(k)}
    target = Path(dest_path) / registry_rel(platform)
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", encoding="utf-8") as f:
        json.dump(ordered, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return ordered


def _with_git_provider(reg, value):
    """A nyilvántartás új `git_provider` értékkel, a kulcs a helyén (a `project_lang` után)."""
    out, placed = {}, False
    for key, val in reg.items():
        if key == "git_provider":
            continue
        out[key] = val
        if key == "project_lang":
            out["git_provider"], placed = value, True
    if not placed:
        out["git_provider"] = value
    return out


def sync_git_provider(dest_path, platform):
    """Egy projekt, egy szolgáltató: a végső érték a projekt minden más nyilvántartásába is
    beíródik (a közös `.ci/` és minden platform `00`-ja ugyanazt lássa); az eltérő régi
    értékről egy sor szól. Szolgáltató nélküli futás a többi nyilvántartáshoz nem nyúl."""
    if not GIT_PROVIDER:
        return
    dest = Path(dest_path)
    for rel, reg in load_registries(dest).items():
        if rel == registry_rel(platform) or not _is_current(reg):
            continue
        old = reg.get("git_provider") or ""
        if old == GIT_PROVIDER:
            continue
        (dest / rel).write_text(json.dumps(_with_git_provider(reg, GIT_PROVIDER), ensure_ascii=False,
                                           indent=2) + "\n", encoding="utf-8")
        if old:
            print(f"  {rel}: git_provider {old} → {GIT_PROVIDER}")


_CI_LINE = re.compile(r'^([A-Z_]+)="([^"]*)"$', re.MULTILINE)


def _ci_value(path, name):
    """Egy bedrótozott `NAME="érték"` sor értéke a `.ci/` egy belépőjéből; a ki nem cserélt
    helyőrző (`__BS_…`) és a hiányzó sor üres."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError:
        return ""
    for key, value in _CI_LINE.findall(text):
        if key == name:
            return "" if value.startswith("__BS_") else value
    return ""


# ── The prerequisites of the framework (`--check-prereqs`) ─────────────────────
# One table for `install.sh` and `install.ps1`: the tool, the command that proves it, the minimum version (None:
# only its presence counts — no minimum can be shown from the switches the framework uses), the level, what it
# is needed for, and how to install it. Python (at least 3.9) is checked by the installers themselves before
# this helper can run: without it they stop. `git` 2.23: the framework uses `git switch` / `git restore`.
# Node.js is not on the list: the framework does not use it; where a tool is an npm package, its install line
# says so.
PREREQ_MESSAGES = ("Prerequisite missing", "Prerequisite too old", "Optional tool missing")
PREREQ_GENERAL = (
    ("git", ("git",), "2.23", "warn", "version control (without git the framework runs in No-VCS mode)",
     "https://git-scm.com/downloads (Linux: your package manager)"),
    ("podman or docker", ("podman", "docker"), None, "warn",
     "the container plugins (e.g. a local Sonar)",
     "https://podman.io/docs/installation or https://docs.docker.com/get-docker/"),
    ("pandoc", ("pandoc",), None, "info", "the PDF export (/as-export-doc) only", "https://pandoc.org/installing.html"),
    ("xelatex", ("xelatex",), None, "info", "the PDF export (/as-export-doc) only",
     "a TeX distribution: TeX Live (Linux, macOS) or MiKTeX (Windows)"),
    ("mermaid-filter", ("mermaid-filter",), None, "info", "the PDF export (/as-export-doc) only",
     "npm install -g mermaid-filter (needs Node.js)"),
)
PREREQ_AGENT = {
    "claude": ("claude", "npm install -g @anthropic-ai/claude-code (needs Node.js)"),
    "copilot": ("copilot", "npm install -g @github/copilot (needs Node.js)"),
    "codex": ("codex", "npm install -g @openai/codex (needs Node.js)"),
    "cursor": ("cursor-agent", "curl https://cursor.com/install -fsS | bash"),
    "antigravity": ("agy", "the Google Antigravity CLI — see its installation guide", "1.2.11"),
    "antigravity-legacy": ("agy", "the Google Antigravity CLI — see its installation guide"),
}
PREREQ_PROVIDER = {
    "github": ("gh", "https://cli.github.com"),
    "gitlab": ("glab", "https://gitlab.com/gitlab-org/cli"),
}


def _tool_version(cmd):
    """The first `N.N[.N]` of `<cmd> --version`, or "" if it prints none."""
    import subprocess
    try:
        out = subprocess.run([cmd, "--version"], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return ""
    m = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", (out.stdout or "") + (out.stderr or ""))
    return m.group(0) if m else ""


def _older(found, minimum):
    def parts(v):
        return tuple(int(x) for x in v.split("."))
    try:
        return parts(found)[:len(parts(minimum))] < parts(minimum)
    except ValueError:
        return False


def prereq_lines(platform=None, provider=None):
    """The `<level>\t<text>` lines of the missing or too old tools. Without a platform: the general tools;
    with one: the command of the chosen agent and of the chosen git provider."""
    rows = []
    if platform is None:
        rows = list(PREREQ_GENERAL)
    else:
        if platform in PREREQ_AGENT:
            # the `agy` minimum: from 1.2.11 it loads the Markdown agents of `.agents/agents/` (the menu of the
            # installers recommends the row by the same version)
            cmd, how, *minimum = PREREQ_AGENT[platform]
            rows.append((cmd, (cmd,), minimum[0] if minimum else None, "warn",
                         f"running the skills with the chosen agent ({platform})", how))
        if provider in PREREQ_PROVIDER:
            cmd, how = PREREQ_PROVIDER[provider]
            rows.append((cmd, (cmd,), None, "warn", f"the steps on the git provider ({provider}: pull request, issues, CI status)", how))
    out = []
    for name, cmds, minimum, level, why, how in rows:
        found = next((c for c in cmds if shutil.which(c)), None)
        need = f" (minimum {minimum})" if minimum else ""
        if found is None:
            head = PREREQ_MESSAGES[2] if level == "info" else PREREQ_MESSAGES[0]
            out.append(f"{level}\t{head} — {name}: not found{need}; needed for: {why}. Install: {how}")
            continue
        if minimum:
            ver = _tool_version(found)
            if ver and _older(ver, minimum):
                out.append(f"warn\t{PREREQ_MESSAGES[1]} — {name} {ver}{need}; needed for: {why}. Install: {how}")
    return out


def check_prereqs(argv):
    """`--check-prereqs [<platform> [<provider>]]`: prints the lines; it never stops the installation."""
    platform = argv[0] if argv else None
    provider = argv[1] if len(argv) > 1 else None
    for line in prereq_lines(platform, provider):
        print(line)


def print_git_provider(dest_path, platform):
    """A shell lekérdezése a menük előtt (csak olvas): `PROVIDER inherited=<érték> ci=<érték>
    ci_agent=<érték>` a standard kimeneten. Az örökölt érték a platform saját nyilvántartásából
    jön; ha annak nincs, a többi nyilvántartás egyetlen különböző értékéből (ellentmondó
    értékeknél nincs öröklés, a figyelmeztetés a hibakimenetre). A `ci=` és a `ci_agent=` a
    `.ci/` `CI_PROVIDER` és `CI_AGENT` sora — csak ha a `.ci/`-t egy másik platform
    nyilvántartása is tartja (különben egy izolált újratelepítés amúgy is törli)."""
    dest = Path(dest_path)
    regs = load_registries(dest)
    own = regs.pop(registry_rel(platform), None) or {}
    inherited = own.get("git_provider") or ""
    if not inherited:
        values = sorted({reg.get("git_provider") for reg in regs.values() if reg.get("git_provider")})
        if len(values) == 1:
            inherited = values[0]
        elif len(values) > 1:
            print(f"  Warning: the registries of the project name different git providers "
                  f"({', '.join(values)}) — none is kept; give --git-provider.", file=sys.stderr)
    ci = ci_agent = ""
    held = any(isinstance(reg.get("files"), dict) and any(rel.startswith(".ci/") for rel in reg["files"])
               for reg in regs.values())
    if held:
        ci = _ci_value(dest / ".ci" / "ci-run-review-merge.sh", "CI_PROVIDER")
        ci_agent = _ci_value(dest / ".ci" / "ci-run-skill.sh", "CI_AGENT")
        if not ci_agent:  # szabály alapú zárás: csak a README áll, a két sorral
            ci = _ci_value(dest / ".ci" / "README.md", "CI_PROVIDER")
            ci_agent = _ci_value(dest / ".ci" / "README.md", "CI_AGENT")
    print(f"PROVIDER inherited={inherited} ci={ci} ci_agent={ci_agent}")


def print_install_version(src_dir, info):
    """A telepítő összefoglalójának verzió-sora — ugyanaz, amit az `as-version` kiír."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "alespec_version", Path(src_dir) / "prompts/scripts/alespec-version.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    print(f"  ale-spec version: {mod.format_line(info, lang='en')}")
    print(f"  documentation links: {doc_url(src_dir, '<page>', '<anchor>')}")
    if info.get("source") == "no-git" and info.get("version") == "unknown":
        print("  (the source is not a git repository, and the `VERSION` file is not filled in — the `version` field is `unknown`)")


# ── a `.alespec-secrets/` és a `.alespec-env/` mappa a célprojektben ──────
# A `.alespec-secrets/` gitignore-olt (a README kivételével) és Claude Code-on
# `permissions.deny` alatt; a `.alespec-env/` a keret nem titkos, gép által
# olvasott beállításai — KÖVETETT, ezért nincs rá `.gitignore`-szabály. A régi
# `secrets/` mappához és a régi szabályokhoz a telepítő nem nyúl: a scriptek a
# régi alakot felismerik, és a kézi lépésekkel állnak meg.
# A `.alespec-docs/` a telepítés terméke (minden telepítés újraírja) — README-kivétel nélkül
# gitignore-olt; egy már követett régi mappához a telepítő nem nyúl.
_SECRETS_GITIGNORE = (".alespec-secrets/*", "!.alespec-secrets/README.md", AGENT_LOCAL_ENV,
                      ".alespec-tls/*", "!.alespec-tls/README.md",
                      ".alespec-requests/*", "!.alespec-requests/README.md",
                      ".alespec-docs/*",
                      # the `/as-brainstorm` working files: raw, local thinking, never a deliverable — an untracked
                      # one would stop `/as-finish-pr` (it needs a clean tree to switch to the main branch)
                      ".as-brainstorm/*")
_SECRETS_DENY = ("Read(./.alespec-secrets/**)", "Edit(./.alespec-secrets/**)")


# ── az ágens-fájlok a `.gitignore`-ban (csak izolált telepítésnél) ─────────────────────
# Izolált úton a telepített keret (skillek, subagentek, scriptek, blokkok, a platform
# beállítása és nyilvántartása) a fejlesztő gépéé: minden telepítés újraírja, ezért nem
# követett. A szabályok a telepítő által most kiírt utak második szintjéből jönnek (pl.
# `.claude/skills/`, `.github/agents/`), így a `.github/workflows/` — a projekt pipeline-ja — és
# a projekt más saját fájljai érintetlenek. Központosított úton a CI a repóból futtatja a
# keretet, ezért ott a blokk kimarad (egy korábbi izolált telepítés blokkját a telepítő
# kiveszi). A már követett fájlokhoz a telepítő nem nyúl: a kivétel parancsát kiírja.
AGENT_GITIGNORE_HEAD = "# ale-spec: agent files (isolated install; every install rewrites them)"


def agent_gitignore_rules(platform, new_files):
    rules = set()
    for rel in new_files:
        parts = rel.split("/")
        if len(parts) < 2 or parts[0].startswith(".alespec-") or parts[0] == ".ci":
            continue
        rules.add(f"{parts[0]}/{parts[1]}" + ("/" if len(parts) > 2 else ""))
    rules.add(registry_rel(platform))
    # a platform beállítását a telepítő a fájllistán kívül írja (közös fájl): az is ágens-fájl
    if platform == "copilot":
        rules.add(".github/copilot/settings.json")
    elif platform == "claude":
        rules.add(".claude/settings.json")
    return sorted(rules)


def _drop_agent_block(lines):
    """A `.gitignore` sorai a telepítő ágens-blokkja nélkül (a fejléctől az első üres sorig)."""
    out, skip = [], False
    for line in lines:
        if line == AGENT_GITIGNORE_HEAD:
            skip = True
            continue
        if skip and not line.strip():
            skip = False
            continue
        if not skip:
            out.append(line)
    return out


def setup_agent_gitignore(dest_path, platform, new_files):
    dest = Path(dest_path)
    gitignore = dest / ".gitignore"
    lines = gitignore.read_text(encoding="utf-8").splitlines() if gitignore.exists() else []
    # szabály alapú zárásnál a CI nem futtatja a keretet: az ágens-fájlok úgy, mint izolált úton
    if SDD_MODE == "centralized" and CI_AGENT != CI_AGENT_NONE:
        if AGENT_GITIGNORE_HEAD in lines:
            gitignore.write_text("\n".join(_drop_agent_block(lines)).rstrip("\n") + "\n", encoding="utf-8")
            print("  .gitignore: the agent-file rules of an earlier isolated install were removed — "
                  "on the centralized path the CI runs the framework from the repository.")
        return
    rules = agent_gitignore_rules(platform, new_files)
    old = set()
    if AGENT_GITIGNORE_HEAD in lines:
        i = lines.index(AGENT_GITIGNORE_HEAD) + 1
        while i < len(lines) and lines[i].strip():
            old.add(lines[i]); i += 1
    merged = sorted(old | set(rules))
    if merged != sorted(old) or AGENT_GITIGNORE_HEAD not in lines:
        body = _drop_agent_block(lines)
        while body and not body[-1].strip():
            body.pop()
        if body:
            body.append("")
        body += [AGENT_GITIGNORE_HEAD] + merged + [""]
        gitignore.write_text("\n".join(body), encoding="utf-8")
    import subprocess
    try:
        r = subprocess.run(["git", "ls-files", "-z", "--", *[x.rstrip("/") for x in merged]], cwd=dest,
                           capture_output=True, text=True, timeout=30)
        tracked = [t for t in r.stdout.split("\0") if t] if r.returncode == 0 else []
    except (OSError, subprocess.SubprocessError):
        tracked = []
    if tracked:
        paths = [m.rstrip("/") for m in merged
                 if any(t == m or (m.endswith("/") and t.startswith(m)) for t in tracked)]
        print("  .gitignore: the agent files are ignored now, but " + str(len(tracked)) + " of them are still "
              "tracked by git. To stop tracking them (the files stay on disk), run in the project:")
        print("    git rm -r --cached -- " + " ".join(paths))
        print('    git commit -m "chore: ale-spec agent files out of git (.gitignore)"')


def setup_secrets(src_dir, dest_path, platform):
    """A `.alespec-secrets/` és a `.alespec-env/` mappa, a `.gitignore`-szabály, és Claude
    Code-nál a `permissions.deny`. A README-ket a `refresh_alespec_readmes` írja (minden
    telepítéskor); a mappák többi tartalmát (a titok- és a beállításfájlokat) soha nem érinti."""
    dest = Path(dest_path)
    env_dir = dest / ".alespec-env"
    env_dir.mkdir(parents=True, exist_ok=True)
    secrets_dir = dest / ".alespec-secrets"
    secrets_dir.mkdir(parents=True, exist_ok=True)
    (dest / ".alespec-tls").mkdir(parents=True, exist_ok=True)

    gitignore = dest / ".gitignore"
    lines = gitignore.read_text(encoding="utf-8").splitlines() if gitignore.exists() else []
    missing = [r for r in _SECRETS_GITIGNORE if r not in lines]
    if missing:
        if lines and lines[-1].strip():
            lines.append("")
        lines.extend(missing)
        gitignore.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if platform == "claude":
        settings = dest / ".claude" / "settings.json"
        data = {}
        if settings.exists():
            try:
                data = json.loads(settings.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                print(f"  Warning: {settings} is not valid JSON — add the .alespec-secrets/ ban by hand.")
                return
        deny = data.setdefault("permissions", {}).setdefault("deny", [])
        for rule in _SECRETS_DENY:
            if rule not in deny:
                deny.append(rule)
        settings.parent.mkdir(parents=True, exist_ok=True)
        settings.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


# A `.alespec-*` mappák README-je a KERETÉ (nyilvántartott keretfájl, rögzített úton): minden
# telepítéskor frissül (a mappa többi fájljához a telepítő nem nyúl). Az első sora ezt ki is
# mondja. A telepítő az `ALESPEC_ALWAYS_CREATED` mappáit maga hozza létre (a `.alespec-plugins/`-t
# is: a beállítás első példánya már az első commitba a README-vel kerül); a `.alespec-issues/`
# README-je akkor települ, ha a mappa már létezik.
ALESPEC_READMES = {
    ".alespec-env": "env-readme.md",
    ".alespec-secrets": "secrets-readme.md",
    ".alespec-hooks": "hooks-readme.md",
    ".alespec-tls": "tls-readme.md",
    ".alespec-issues": "issues-readme.md",
    ".alespec-requests": "requests-readme.md",
    ".alespec-plugins": "plugins-readme.md",
}


ALESPEC_ALWAYS_CREATED = (".alespec-env", ".alespec-secrets", ".alespec-hooks", ".alespec-tls",
                          ".alespec-requests", ".alespec-plugins")


def refresh_alespec_readmes(src_dir, dest_path):
    """A `.alespec-*` mappák `README.md`-je a projekt nyelvén (`write_tracked`); a kiírás
    után egy sor jelzi, ha egy README létrejött vagy a tartalma változott („frissítve”)."""
    dest = Path(dest_path)
    lang_dir = Path(src_dir) / "prompts" / "lang" / PROJECT_LANG
    for folder, name in ALESPEC_READMES.items():
        src = lang_dir / name
        if not src.is_file() or (folder not in ALESPEC_ALWAYS_CREATED and not (dest / folder).is_dir()):
            continue
        target = dest / folder / "README.md"
        new = src.read_text(encoding="utf-8")
        old = target.read_text(encoding="utf-8") if target.is_file() else None
        write_tracked(target, new)
        if old == new:
            continue
        state = "created" if old is None else "refreshed"
        AFTER_INSTALL.append(lambda f=folder, st=state: print(f"  {f}/README.md: {st}"))


# ── A felhasználói dokumentáció a projektben: `.alespec-docs/` ─────────────────────
# A `docs/<projekt-nyelv>/` fa a projekt közös keret-mappájába települ (megosztott keretfájl,
# minden platform nyilvántartja, minden telepítés frissíti, az `--uninstall` törli) — így az
# `/as-help` és a fejlesztő helyben olvassa, a keret (esetleg privát) repója nélkül. Az
# induló fájl (`00-KEZDD-ITT.md` / `00-START-HERE.md`) a verzióval; a mappán kívülre mutató
# linkek: a főoldalé az induló fájlra, a többi a telepített verzió URL-jére, a kép a mappába.
ALESPEC_DOCS = ".alespec-docs"
DOCS_START_FILE = {"hu": "00-KEZDD-ITT.md", "en": "00-START-HERE.md"}
_OUT_LINK_RE = re.compile(r"\]\((?P<path>\.\./[^)\s#]+)(?P<anchor>#[^)\s]*)?\)")


def repo_file_url(src_dir, path):
    """A keret repójának egy fájlja a telepített verzión (a doksi-linkek alapcímével)."""
    return f"{DOCS_BASE_URL.rstrip('/')}/{DOCS_REPO_NAME}/blob/{docs_ref(src_dir)}/{path}"


def install_alespec_docs(src_dir, dest_path):
    src = Path(src_dir) / "docs" / PROJECT_LANG
    if not src.is_dir():
        return
    dest = Path(dest_path) / ALESPEC_DOCS
    start = DOCS_START_FILE.get(PROJECT_LANG, DOCS_START_FILE["en"])
    assets = set()

    def _fix(m):
        path, anchor = m.group("path"), m.group("anchor") or ""
        parts = Path(path).parts
        if path in ("../../README.md", "../../README-HU.md"):
            return f"]({start})"
        if parts[:2] == ("..", "assets"):
            assets.add(Path(*parts[2:]).as_posix())
            return f"](assets/{Path(*parts[2:]).as_posix()}{anchor})"
        if parts[0] == ".." and parts[1] == "..":
            return f"]({repo_file_url(src_dir, Path(*parts[2:]).as_posix())}{anchor})"
        if parts[0] == ".." and len(parts) > 2:
            return f"]({repo_file_url(src_dir, 'docs/' + Path(*parts[1:]).as_posix())}{anchor})"
        return m.group(0)
    for page in sorted(src.glob("*.md")):
        text = _OUT_LINK_RE.sub(_fix, page.read_text(encoding="utf-8"))
        write_tracked(dest / page.name, text)
    for rel in sorted(assets):
        f = Path(src_dir) / "docs" / "assets" / rel
        if f.is_file():
            write_tracked(dest / "assets" / rel, f.read_bytes())
    info = source_version(src_dir)
    # csak a verzió (címke, vagy snapshotnál a `git describe` alakja): az ág neve leválasztott
    # HEAD-nél (CI-checkout, worktree) hiányzik — a fájl tartalma ne függjön a checkout módjától
    version = info.get("version") or "unknown"
    body = _read_shared_include(src_dir, "lang/alespec-docs.md#indulo-fajl").replace("{version}", version)
    write_tracked(dest / start, body.rstrip("\n") + "\n")


def setup_hooks(src_dir, dest_path):
    """A projekt-tulajdonú `.alespec-hooks/` mappa: a `sandbox.sh` vázat csak akkor hozza
    létre, ha nincs meg (futtatható bittel), meglévőt SOHA nem ír felül és nem töröl.
    Mindkét üzemmódban: a próba-telepítés helyben és a PR körében is ezt a hookot hívja."""
    hooks_dir = Path(dest_path) / ".alespec-hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    target = hooks_dir / "sandbox.sh"
    src = Path(src_dir) / "prompts" / "hooks" / PROJECT_LANG / "sandbox.sh"
    if not src.is_file():
        src = Path(src_dir) / "prompts" / "hooks" / "hu" / "sandbox.sh"
    keys = load_status_keys(src_dir, lang="en")
    if target.exists():
        print(f"  .alespec-hooks/sandbox.sh: {keys['ui']['hook_kept']}")
        return
    shutil.copy(src, target)
    target.chmod(0o755)
    print(f"  .alespec-hooks/sandbox.sh: {keys['ui']['hook_created']}")


# ── `install-plugin.sh` / `install-plugin.ps1`: a plugin-kód telepítése ──
# A két shell-csomagoló vékony: a lista, a telepítés és az eltávolítás itt él, egy logikával.
#   install-helper.py --plugin list      <src_dir> <dest> [--marked a,b] [--cursor N]   # a lista (a jelöléssel; a kurzor sora)
#   install-helper.py --plugin names     <src_dir> <dest>                  # sorszám<TAB>név<TAB>jelölhető (0/1)
#   install-helper.py --plugin install   <src_dir> <dest> <név>…
#   install-helper.py --plugin uninstall <src_dir> <dest> <név>…
# Kilépő kód: 0 rendben · 1 hibás hívás, ismeretlen vagy nem telepített plugin, nem létező
# mappa · 2 a plugin ellenőrzése vagy öntesztje bukott (semmi nem települt) · 3 a mappában
# nincs telepített keret („run install.sh first”). A kiírás angol (a telepítő felülete).
# A plugin-kód csak script (a skillek és az ágensek nem változnak): a futó ágens-munkamenet a
# következő pont-futtatáskor már az új kódot hívja — újraindítás nem kell (a keret telepítője kéri).
PLUGIN_NO_RESTART = ("No agent restart needed: plugin code is only scripts (the skills and agents did not change); "
                     "running agent sessions use it at the next anchor run.")
PLUGIN_NEXT_STEP = ("Next step, in the project's root: ./alespec plugin setup <code> (on Windows: "
                    ".\\alespec.ps1 plugin setup <code>) — the installer installs code only, no instance.")


def plugin_error(message, code=1):
    """A `install-plugin` hibasora (a stderr-re) és a kilépő kód."""
    print(f"  ✖  Error: {message}", file=sys.stderr, flush=True)
    return code


def plugin_platforms(dest):
    """[(platform, nyilvántartás útja, scriptek útja, nyilvántartás)] — a projekt mai (fájllistás)
    telepítései."""
    out = []
    for rel, reg in load_registries(dest).items():
        if not _is_current(reg):
            continue
        platform = reg.get("platform")
        if platform not in SCRIPTS_DIR_BY_PLATFORM:
            platform = next((p for p in SCRIPTS_DIR_BY_PLATFORM if registry_rel(p) == rel), rel)
        out.append((platform, rel, (Path(rel).parent / "scripts").as_posix(), reg))
    return sorted(out)


def _code_prefixes(scripts_rel, name):
    """A kód nyilvántartott útjainak előtagjai: a mai (`.alespec-plugins/src/<név>/`) és a régi, platformonkénti
    (`<scripts>/plugins/<név>/` — a frissítés kitakarítja)."""
    return [f"{PLUGIN_SRC_REL}/{name}/", f"{scripts_rel}/plugins/{name}/"]


def _installed_plugin_version(dest, scripts_rel, name, reg=None):
    """A platformon nyilvántartott kód verziója, vagy None (nincs telepítve): a közös `.alespec-plugins/src/`
    kódja, ha a platform nyilvántartása tud róla (`reg`), különben a régi, platformonkénti helyé."""
    manifest = Path(dest) / PLUGIN_SRC_REL / name / "plugin.json"
    if not (manifest.is_file() and (reg is None or name in (reg.get("plugins") or {}))):
        manifest = Path(dest) / scripts_rel / "plugins" / name / "plugin.json"
    if not manifest.is_file():
        return None
    try:
        version = json.loads(manifest.read_text(encoding="utf-8")).get("version")
    except (OSError, ValueError, AttributeError):
        version = None
    return version if isinstance(version, str) and version else "?"


def _write_registry(dest, rel, reg):
    """A nyilvántartás kiírása; a `plugins` mező a `files` előtt áll."""
    plugins = dict(sorted((reg.get("plugins") or {}).items()))
    out = {}
    for key, value in reg.items():
        if key == "plugins":
            continue
        if key == "files":
            out["plugins"] = plugins
        out[key] = value
    if "plugins" not in out:
        out["plugins"] = plugins
    (Path(dest) / rel).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _plugin_code_changed(entry, name, files):
    """Eltér-e egy platformon telepített kód a gyári forrástól (azonos verziószám mellett is):
    a nyilvántartás fájl-lenyomatai a forrás fájljaihoz mérve."""
    _, _, scripts_rel, reg = entry
    prefix = f"{PLUGIN_SRC_REL}/{name}/"
    installed = {rel[len(prefix):]: h for rel, h in (reg.get("files") or {}).items() if rel.startswith(prefix)}
    return installed != {rel: _sha256(data) for rel, data in files.items()}


def plugin_rows(src_dir, dest):
    """[(név, adatlap, {platform: verzió vagy None}, állapot-szöveg, teendő)] — a teendő: `install` (nincs fent
    minden platformon), `update` (régebbi verzió, vagy azonos verziószámmal eltérő kód), vagy "" (naprakész,
    vagy érvénytelen adatlap: nem jelölhető)."""
    plats = plugin_platforms(dest)
    multi = len(plats) > 1
    rows = []
    for name, manifest in factory_plugins(src_dir).items():
        src_version = (manifest or {}).get("version") or "?"
        per = {p: _installed_plugin_version(dest, srel, name, reg) for p, _, srel, reg in plats}
        inst = {p: v for p, v in per.items() if v}
        files = plugin_source_files(src_dir, name) if manifest is not None else {}
        changed = {e[0] for e in plats if per.get(e[0]) == src_version and _plugin_code_changed(e, name, files)}
        status = ""
        if inst:
            groups = {}
            for p, v in inst.items():
                note = (f", {src_version} available" if v != src_version
                        else ", changed in the source" if p in changed else ", up to date")
                groups.setdefault((v, note), []).append(p)
            parts = []
            for (v, note), ps in sorted(groups.items()):
                parts.append((f"{', '.join(ps)} " if multi else "") + f"({v}{note})")
            status = ("installed: " if multi else "installed ") + "; ".join(parts)
            missing = [p for p, v in per.items() if not v]
            if missing:
                status += f"; not on: {', '.join(missing)}"
        if name in DEFAULT_PLUGINS:
            status = "base plugin (always installed)" + (f" · {status}" if status else "")
        action = ("" if manifest is None else "install" if any(not v for v in per.values())
                  else "update" if any(v != src_version for v in per.values()) or changed else "")
        rows.append((name, manifest, per, status, action))
    return rows


def _plugin_target(dest):
    """A célmappa ellenőrzése: (platformok, None) vagy (None, kilépő kód) a hibasorral."""
    if not Path(dest).is_dir():
        return None, plugin_error(f"The target folder does not exist: {dest}")
    plats = plugin_platforms(dest)
    if not plats:
        return None, plugin_error(
            f"No ale-spec installation in {project_root(dest)} (no alespec-install.json in any "
            "platform folder) — run install.sh first (Windows: install.ps1).", 3)
    return plats, None


def plugin_list(src_dir, dest, marked=None, cursor=None):
    """A gyári pluginok listája az állapottal; `marked` mellett (interaktív mód) a jelölhetők
    előtt `[ ]` / `[x]`; `cursor` mellett (a nyilas kijelölő) a kurzor sora előtt `❯`."""
    plats, err = _plugin_target(dest)
    if err is not None:
        return err
    rows = plugin_rows(src_dir, dest)
    print(f"  Project: {project_root(dest)}")
    print(f"  Installed platforms: {', '.join(p for p, _, _, _ in plats)}")
    print("")
    width = max([len(r[0]) for r in rows] + [6])
    # interaktív módban két jelölő-oszlop: Install (zöld) a még nem telepítettnek, Update (sárga) a
    # régebbinek vagy a változottnak; a naprakésznek egyik sincs
    color = not os.environ.get("NO_COLOR")
    green, yellow, reset = ("\033[38;5;82m", "\033[38;5;220m", "\033[0m") if color else ("", "", "")
    lead = "Install Update  " if marked is not None else ""
    pointer = "  " if cursor is not None else ""
    print(f"  {pointer}{lead}{'#':>2}  {'Plugin':<{width}}  {'Type':<7}  {'Version':<7}  Status")
    for i, (name, manifest, _, status, action) in enumerate(rows, 1):
        m = manifest or {}
        if marked is not None:
            box = "[x]" if name in marked else "[ ]"
            lead = ((f"  {green}{box}{reset}  " if action == "install" else "       ")
                    + (f"  {yellow}{box}{reset}    " if action == "update" else "         "))
        if cursor is not None:
            lead = ("❯ " if i == cursor else "  ") + lead
        print(f"  {lead}{i:>2}  {name:<{width}}  {str(m.get('type', '?')):<7}  "
              f"{str(m.get('version', '?')):<7}  {status}".rstrip())
        desc = m.get("description") if manifest is not None else "(invalid plugin.json)"
        # a kurzoros (nyilas) módban csak a kurzor sorának leírása: a kép rövid, nem görget
        if desc and (cursor is None or i == cursor):
            pad = " " * len(_ANSI_RE.sub("", lead))
            print(f"  {pad}    {desc}")
    return 0


def plugin_names(src_dir, dest):
    plats, err = _plugin_target(dest)
    if err is not None:
        return err
    for i, (name, _, _, _, action) in enumerate(plugin_rows(src_dir, dest), 1):
        print(f"{i}\t{name}\t{1 if action else 0}")
    return 0


def _install_code(dest, entry, name, files, version):
    """Egy plugin kódja a közös `.alespec-plugins/src/<név>/`-be, egy platform nyilvántartásával (minden
    platformra ugyanaz a fájl, azonos lenyomattal); a nyilvántartás `files` és `plugins` mezője frissül. A régi
    változat már nem szállított, változatlan fájlja — és a régi, platformonkénti helyének fájljai — törlődnek."""
    platform, reg_rel, scripts_rel, reg = entry
    dest = Path(dest)
    prefix = f"{PLUGIN_SRC_REL}/{name}/"
    old = {rel: h for rel, h in reg["files"].items() if any(rel.startswith(x) for x in _code_prefixes(scripts_rel, name))}
    for rel, data in files.items():
        target = dest / prefix / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        reg["files"][prefix + rel] = _sha256(data)
    for rel, digest in sorted(old.items()):
        if rel.startswith(prefix) and rel[len(prefix):] in files:
            continue
        target = dest / rel
        if target.is_file() and _file_sha256(target) == digest:
            target.unlink()
            _prune_empty_dirs(dest, rel)
        elif target.is_file():
            print(f"  ⚠  {rel}: locally modified, no longer part of the plugin — it stays, untracked")
        del reg["files"][rel]
    reg.setdefault("plugins", {})[name] = version
    reg["files"] = dict(sorted(reg["files"].items()))
    _write_registry(dest, reg_rel, reg)


def plugin_install(src_dir, dest, names):
    plats, err = _plugin_target(dest)
    if err is not None:
        return err
    factory = factory_plugins(src_dir)
    unknown = [n for n in names if n not in factory]
    if unknown:
        return plugin_error(f"Unknown plugin: {', '.join(unknown)} (factory plugins: "
                            f"{', '.join(factory)}; see --list)")
    names = list(dict.fromkeys(names))
    checked, failed = {}, []
    for name in names:
        ok, version, line = check_plugin(src_dir, name)
        if not ok:
            failed.append((name, line))
        checked[name] = (version, line)
    if failed:
        for name, line in failed:
            plugin_error(f"The plugin {name} was rejected: {line}", 2)
        print("  Nothing was installed.", flush=True)
        return 2
    print(f"  Project: {project_root(dest)}")
    for name in names:
        version, line = checked[name]
        files = plugin_source_files(src_dir, name)
        before = sorted({v for v in (_installed_plugin_version(dest, srel, name, reg) for _, _, srel, reg in plats)
                         if v})
        changed = any(_plugin_code_changed(e, name, files) for e in plats)
        for entry in plats:
            _install_code(dest, entry, name, files, version)
        how = ("installed" if not before
               else f"updated from {', '.join(before)}" if before != [version]
               else "updated (new code under the same version)" if changed else "reinstalled (unchanged)")
        print(f"  ✔  {name} {version} {how} (code only) into {PLUGIN_SRC_REL}/{name}/ — shared by: "
              f"{', '.join(p for p, _, _, _ in plats)}")
        # a gyári alapértékekkel futó önteszt egy már beállított példány mellett félrevezető
        if line and not plugin_instances(dest, name):
            print(f"  ⚠  {line.lstrip('⚠ ').strip()}")
    stale = _framework_behind(src_dir, plats)
    if stale:
        print(f"  ⚠  The framework in the project ({stale}) is not the one of this repository "
              f"({source_version(src_dir).get('version')}): the plugin code may call what only the newer framework"
              f" has. Install the framework again first: ./install.sh --path {project_root(dest)} --force"
              " (Windows: .\\install.ps1 -Path <project> -Force), then run the instance's check.")
    print(f"  {PLUGIN_NEXT_STEP}")
    print(f"  {PLUGIN_NO_RESTART}")
    return 0


def _framework_behind(src_dir, plats):
    """A projektben telepített keret verziója, ha nem az, amiből a plugint most telepítjük (a plugin-kód a
    keret scriptjeit — `alespec_plugin.py`, `plugin-run.py` — hívja: az újabb kód a régebbi kereten elbukhat);
    None, ha egyezik, vagy nem mérhető (a forrás git nélküli és verziója ismeretlen)."""
    src = source_version(src_dir)
    for _, _, _, reg in plats:
        if src.get("commit") and reg.get("commit"):
            if reg["commit"] != src["commit"]:
                return reg.get("version") or reg["commit"][:7]
        elif src.get("version") not in (None, "unknown") and reg.get("version") != src.get("version"):
            return reg.get("version") or "unknown"
    return None


def plugin_instances(dest, name):
    """A példányok (`<NN>-<név>`), amelyek erre a kódra épülnek."""
    out = []
    for cfg in _instance_configs(dest):
        try:
            data = json.loads(cfg.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(data, dict) and data.get("plugin") == name:
            out.append(cfg.parent.name)
    return out


def plugin_uninstall(src_dir, dest, names):
    plats, err = _plugin_target(dest)
    if err is not None:
        return err
    names = list(dict.fromkeys(names))
    base = [n for n in names if n in DEFAULT_PLUGINS]
    if base:
        return plugin_error(f"{', '.join(base)}: a base plugin of the framework ({', '.join(DEFAULT_PLUGINS)}) — it "
                            "always stays installed; switch its instances off instead: ./alespec plugin disable <instance>")
    missing = [n for n in names
               if not any(_installed_plugin_version(dest, srel, n, reg) or n in (reg.get("plugins") or {})
                          for _, _, srel, reg in plats)]
    if missing:
        return plugin_error(f"Not installed in {project_root(dest)}: {', '.join(missing)} "
                            "(see --list)")
    destp = Path(dest)
    print(f"  Project: {project_root(dest)}")
    for name in names:
        done = []
        for platform, reg_rel, scripts_rel, reg in plats:
            prefixes = _code_prefixes(scripts_rel, name)
            tracked = {rel: h for rel, h in reg["files"].items() if any(rel.startswith(x) for x in prefixes)}
            if not tracked and name not in (reg.get("plugins") or {}) \
                    and not _installed_plugin_version(dest, scripts_rel, name, reg):
                continue
            for rel, digest in sorted(tracked.items()):
                target = destp / rel
                if target.is_file() and _file_sha256(target) != digest:
                    print(f"  ⚠  {rel}: locally modified — it stays, untracked")
                elif target.is_file():
                    target.unlink()
                    _prune_empty_dirs(destp, rel)
                del reg["files"][rel]
            (reg.get("plugins") or {}).pop(name, None)
            _write_registry(dest, reg_rel, reg)
            done.append(platform)
        left = destp / PLUGIN_SRC_REL / name
        if left.is_dir() and any(left.rglob("*")):
            print(f"  ⚠  {PLUGIN_SRC_REL}/{name}/ still holds files the framework does not track — delete them by hand")
        print(f"  ✔  {name} removed (code, {PLUGIN_SRC_REL}/{name}/) — it was shared by: {', '.join(done)}")
        kept = plugin_instances(dest, name)
        if kept:
            print(f"  Kept instances of {name} (they belong to the project): {', '.join(kept)}")
            print("     Without the code they stop with FAIL_FATAL (\"code missing\") — take them off or "
                  "switch them off with ./alespec plugin unset | disable <instance>, or install the code again.")
    return 0


def plugin_main(argv):
    """`install-helper.py --plugin <parancs> <src_dir> <dest> …` — az `install-plugin` magja."""
    try:
        sys.stdout.reconfigure(line_buffering=True)
    except (AttributeError, ValueError):
        pass
    usage = ("Usage: install-helper.py --plugin list|names|install|uninstall <src_dir> <dest> "
             "[--marked a,b] [<name>…]")
    if len(argv) < 3:
        return plugin_error(usage)
    cmd, src_dir, dest, rest = argv[0], argv[1], argv[2], argv[3:]
    if cmd == "list":
        marked = cursor = None
        # `--marked=a,b` is: a Windows PowerShell 5.1 a natív programnak az üres argumentumot eldobja
        # (`--marked ""` → `--marked`), ezért a PowerShell-felület az egybeírt alakot adja; a különírt alak
        # érték nélkül (a végén, vagy egy kapcsoló előtt) üres jelölés
        while rest:
            if rest[0].startswith("--marked="):
                marked = {x for x in rest[0].split("=", 1)[1].split(",") if x}
                rest = rest[1:]
                continue
            if rest[0] == "--marked" and (len(rest) == 1 or rest[1].startswith("--")):
                marked = set()
                rest = rest[1:]
                continue
            if rest[0] == "--marked" and len(rest) >= 2:
                marked = {x for x in rest[1].split(",") if x}
            elif rest[0] == "--cursor" and len(rest) >= 2 and rest[1].isdigit():
                cursor = int(rest[1])
            else:
                return plugin_error(usage)
            rest = rest[2:]
        return plugin_list(src_dir, dest, marked, cursor)
    if cmd == "names" and not rest:
        return plugin_names(src_dir, dest)
    if cmd in ("install", "uninstall"):
        if not rest:
            return plugin_error("No plugin name given (see --list).")
        return (plugin_install if cmd == "install" else plugin_uninstall)(src_dir, dest, rest)
    return plugin_error(usage)


# ── A gépen lévő telepítések listája (`history`) ─────────────────────────────────────────────
# A telepítő klónjának gitignore-olt `history` fájlja a gépen telepített projektek útvonalait
# tartja — csak az útvonalakat: soronként `PROJECT=<útvonal>`, és egy `LAST=<útvonal>` sor a
# legutóbbiról. Az ágenseket, a verziójukat és a beállításaikat a telepítő minden induláskor a
# projektek saját `alespec-install.json`-jaiból olvassa ki (felderítés). A régi, egyprojektes
# forma (`LAST_PROJECT_PATH=`) az első olvasáskor a lista első eleme lesz.
# Az `ALESPEC_NO_HISTORY=1` környezeti változó mellett a lista nem íródik és nem olvasódik: a
# tesztfuttatók így tartják érintetlenül a valódi repó fájlját.

HISTORY_HEADER = ("# AleSpec installation history — generated automatically, do not edit by hand.\n"
                  "# The installer lists these projects on the next run; LAST is the most recent one.\n")
OLD_SETTINGS_NOTE = "old installation, its settings are unknown — reinstall it once with option 3"
TREE_HEADER = ("Every agent in every folder keeps its ale-spec installation settings. "
               "To change them, choose option 3 in the previous menu.")
PATH_ROW_LABEL = "not on the list — I'll enter the project path"


def history_disabled():
    return os.environ.get("ALESPEC_NO_HISTORY", "") not in ("", "0")


def _norm_path(path):
    return os.path.normcase(os.path.abspath(path))


def history_read(hist):
    """A lista: (útvonalak sorrendben, a legutóbbi vagy None). A régi `LAST_PROJECT_PATH=` sor
    is olvasható (a lista első eleme és a legutóbbi)."""
    if history_disabled():
        return [], None
    try:
        lines = Path(hist).read_text(encoding="utf-8").splitlines()
    except OSError:
        return [], None
    paths, last = [], None
    for line in lines:
        line = line.rstrip("\r")
        for key in ("PROJECT=", "LAST=", "LAST_PROJECT_PATH="):
            if line.startswith(key):
                value = line[len(key):].strip()
                if not value:
                    break
                if key != "LAST=" and _norm_path(value) not in {_norm_path(p) for p in paths}:
                    paths.append(value)
                if key != "PROJECT=":
                    last = value
                break
    if last and _norm_path(last) not in {_norm_path(p) for p in paths}:
        paths.append(last)
    return paths, last


def history_write(hist, paths, last):
    if history_disabled():
        return
    body = HISTORY_HEADER + "".join(f"PROJECT={p}\n" for p in paths)
    if last:
        body += f"LAST={last}\n"
    tmp = f"{hist}.tmp.{os.getpid()}"
    try:
        Path(tmp).write_text(body, encoding="utf-8")
        os.replace(tmp, hist)
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass
        print(f"  Warning: could not save the installation history ({hist}).", file=sys.stderr)


def history_add(hist, path):
    """Egy telepítés a listára (a végére, ha új), és ő a legutóbbi."""
    if history_disabled():
        return
    path = os.path.abspath(path)
    paths, _ = history_read(hist)
    if _norm_path(path) not in {_norm_path(p) for p in paths}:
        paths.append(path)
    history_write(hist, paths, path)


def history_forget(hist, path):
    """Eltávolítás után: ha a projektben nem maradt ágens, lekerül a listáról."""
    if history_disabled() or load_registries(path):
        return
    paths, last = history_read(hist)
    keep = [p for p in paths if _norm_path(p) != _norm_path(path)]
    if len(keep) == len(paths):
        return
    if last and _norm_path(last) == _norm_path(path):
        last = keep[-1] if keep else None
    history_write(hist, keep, last)


def _version_key(version, base, since):
    """Összevethető kulcs (semver-hármas, a címke óta eltelt commitok); None, ha nem olvasható."""
    text = base or version or ""
    m = re.match(r"^v?(\d+)\.(\d+)\.(\d+)", text)
    if not m:
        return None
    if since is None and base is None:
        d = re.match(r"^.+-(\d+)-g[0-9a-f]+$", version or "")
        since = int(d.group(1)) if d else 0
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)), int(since or 0))


def agent_settings(dest, reg):
    """Egy telepített ágens telepítési beállításai a naplóból és a `.ci/`-ből: a sor kiírásához
    és az újratelepítés kapcsolóihoz. Régi (fájllista nélküli) naplónál None."""
    if not _is_current(reg):
        return None
    dest = Path(dest)
    regs = load_registries(dest)
    central = any(isinstance(r.get("files"), dict) and any(k.startswith(".ci/") for k in r["files"])
                  for r in regs.values())
    s = {"platform": reg.get("platform") or "", "prompt_lang": reg.get("prompt_lang") or "",
         "project_lang": reg.get("project_lang") or "", "git_provider": reg.get("git_provider") or "",
         "docs_base_url": reg.get("docs_base_url") or "", "training": bool(reg.get("training_mode")),
         "sdd_mode": "centralized" if central else "isolated", "ci_agent": "",
         "ci_agent_command": "", "ci_agent_permissions": ""}
    if central:
        s["ci_agent"] = _ci_value(dest / ".ci" / "ci-run-skill.sh", "CI_AGENT")
        if s["ci_agent"]:
            s["ci_agent_command"] = _shell_unquote(
                _ci_value(dest / ".ci" / "ci-run-skill.sh", "CI_AGENT_COMMAND_BUILTIN"))
            if s["ci_agent"] == "antigravity":
                s["ci_agent_permissions"] = _ci_value(dest / ".ci" / "ci-run-skill.sh",
                                                      "CI_AGENT_PERMISSIONS") or "rules"
        else:
            s["ci_agent"] = _ci_value(dest / ".ci" / "README.md", "CI_AGENT") or "none"
    return s


def _shell_unquote(value):
    """A `_shell_double_quoted` visszafelé (a `.ci/` bedrótozott sorának értéke)."""
    return re.sub(r'\\([\\"$`])', r"\1", value or "")


def settings_label(s):
    """A sor zárójeles része: a telepítéskor kérdezett beállítások (a gyakorló mód pirossal)."""
    if s["sdd_mode"] == "isolated":
        ci = "local CI"
    elif s["ci_agent"] == "none":
        ci = "remote CI with no alespec"
    else:
        ci = "remote CI with alespec"
    parts = []
    if s["training"]:
        color = not os.environ.get("NO_COLOR")
        red, reset = ("\033[38;5;196m", "\033[0m") if color else ("", "")
        parts.append(f"{red}training mode{reset}")
    parts += [ci, f"project: {s['project_lang']}", f"prompts: {s['prompt_lang']}"]
    return " · ".join(parts)


_DIR_PLATFORM = {".claude": "claude", ".agents": "antigravity", ".codex": "codex",
                 ".github": "copilot", ".cursor": "cursor"}


def _project_agents(path, src_key):
    """Egy projekt ágensei a naplóikból (id nélkül)."""
    agents = []
    for rel, reg in sorted(load_registries(path).items()):
        settings = agent_settings(path, reg)
        platform = reg.get("platform") or _DIR_PLATFORM.get(Path(rel).parent.as_posix(), rel)
        key = _version_key(reg.get("version"), reg.get("base_version"), reg.get("commits_since"))
        agents.append({"platform": platform, "version": reg.get("version") or "unknown",
                       "settings": settings, "old": settings is None, "rel": rel,
                       "newer": bool(key and src_key and key > src_key)})
    return agents


def _number(projects):
    for i, p in enumerate(projects, 1):
        for j, a in enumerate(p["agents"], 1):
            a["id"] = f"{i}.{j}"
    return projects


def discover(src_dir, hist, only=None):
    """A lista felderítése: ([{path, agents: [{id, platform, version, settings, newer, old}]}]
    az élő projektekre, a törölt útvonalak — nem létezik, vagy nincs benne napló —, a forrás
    verziója). `only` mellett csak az az egy projekt (akkor is, ha nincs a listán)."""
    paths, _ = history_read(hist)
    if only is not None:
        paths = [os.path.abspath(only)]
    src = source_version(src_dir)
    src_key = _version_key(src.get("version"), src.get("base_version"), src.get("commits_since"))
    projects, deleted = [], []
    for path in paths:
        agents = _project_agents(path, src_key) if os.path.isdir(path) else []
        if agents:
            projects.append({"path": path, "agents": agents})
        else:
            deleted.append(path)
    return _number(projects), deleted, src.get("version") or "unknown"


def tree_rows(projects, mode):
    """A fa sorai a kurzorhoz: (fajta, projekt-index, ágens-index); `update` módban az első
    sor az `all`, `select` módban az utolsó a „nincs a listán” sor."""
    rows = [("all", None, None)] if mode == "update" else []
    for i, p in enumerate(projects):
        rows.append(("project", i, None))
        if mode == "project":
            continue                     # az `install-plugin`: csak a projektek (a plugin minden ágensé közös)
        for j, _ in enumerate(p["agents"]):
            rows.append(("agent", i, j))
    if mode in ("select", "project"):
        rows.append(("path", None, None))
    return rows


def cursor_rows(projects, mode):
    """A sorok indexei (0-tól), amelyeken a kurzor megállhat: `update` módban minden sor, `select`
    módban csak az ágensek és a „nincs a listán” sor — a projekt fejléce nem választható, mert a
    3-as pont egy ágenst telepít újra. A shell kurzora (1-től) ebben a listában lép."""
    rows = tree_rows(projects, mode)
    if mode == "update":
        return list(range(len(rows)))
    # `project` mód (az `install-plugin`): a plugin a projekté, minden ágensé közös — csak a projektek
    # sorai állnak (ágens-sorok nélkül)
    stop = ("project", "path") if mode == "project" else ("agent", "path")
    return [n for n, (kind, _, _) in enumerate(rows) if kind in stop]


def _selectable(agent):
    return not agent["old"]


def default_marked(projects):
    """Alapból minden frissíthető ágens kipipálva, kivéve a forrásnál újabbat."""
    return {a["id"] for p in projects for a in p["agents"] if _selectable(a) and not a["newer"]}


def toggle_marked(projects, mode, marked, row):
    """A pipa a `row`-adik soron (1-től): az `all` mindent, a projekt az összes ágensét, az ágens a
    sajátját fordítja. Visszaad: (új jelölés, üzenet vagy None)."""
    rows = tree_rows(projects, mode)
    if not 1 <= row <= len(rows):
        return marked, None
    kind, i, j = rows[row - 1]
    if kind == "all":
        group = [a for p in projects for a in p["agents"] if _selectable(a)]
    elif kind == "project":
        group = [a for a in projects[i]["agents"] if _selectable(a)]
    else:
        a = projects[i]["agents"][j]
        if not _selectable(a):
            return marked, f"{a['platform']} in {projects[i]['path']}: {OLD_SETTINGS_NOTE}"
        group = [a]
    ids = {a["id"] for a in group}
    if not ids:
        return marked, "Nothing to update here."
    return (marked - ids) if ids <= marked else (marked | ids), None


def draw_tree(projects, mode, marked, cursor, src_version):
    """A fa kiírása (a kurzor sora kiemelve); `update` módban pipákkal."""
    color = not os.environ.get("NO_COLOR")
    rev, dim, yellow, reset = (("\033[7m", "\033[2m", "\033[38;5;220m", "\033[0m") if color
                               else ("", "", "", ""))
    rows = tree_rows(projects, mode)
    stops = cursor_rows(projects, mode)
    at = stops[cursor - 1] + 1 if cursor and 1 <= cursor <= len(stops) else None
    if mode == "update":
        print(f"  {TREE_HEADER}")
        print("")

    def box(ids):
        if mode != "update":
            return ""
        ids = set(ids)
        if not ids:
            return "[-] "
        return "[x] " if ids <= marked else "[ ] "

    for n, (kind, i, j) in enumerate(rows, 1):
        if kind == "all":
            text = box(a["id"] for p in projects for a in p["agents"] if _selectable(a)) + "all"
        elif kind == "project":
            p = projects[i]
            text = box(a["id"] for a in p["agents"] if _selectable(a)) + p["path"]
        elif kind == "agent":
            a = projects[i]["agents"][j]
            mark = box([a["id"]] if _selectable(a) else [])
            if a["old"]:
                text = f"    {mark}{a['platform']}: {a['version']} — {OLD_SETTINGS_NOTE}"
            else:
                text = f"    {mark}{a['platform']}: {a['version']} ({settings_label(a['settings'])})"
                if a["newer"]:
                    text += f" {yellow}newer than the source: {a['version']} > {src_version}{reset}"
        else:
            text = PATH_ROW_LABEL
        if n == at:
            print(f"  ❯ {rev}{text}{reset}")
        else:
            print(f"    {text}")
    if not projects and mode == "update":
        print(f"    {dim}(no installation on the list){reset}")


def _helper_argv(src_dir, dest, s):
    """Az `install-helper.py` hívása egy ágens saját beállításaival (az újratelepítéshez)."""
    argv = [sys.executable, os.path.abspath(__file__), s["platform"], src_dir, dest,
            s["prompt_lang"] or "en", s["project_lang"] or "en", "--sdd-mode", s["sdd_mode"]]
    if s["sdd_mode"] == "centralized" and s["ci_agent"]:
        argv += ["--ci-agent", s["ci_agent"]]
        if s["ci_agent"] == "command" and s["ci_agent_command"]:
            argv += ["--ci-agent-command", s["ci_agent_command"]]
        if s["ci_agent"] == "antigravity" and s["ci_agent_permissions"]:
            argv += ["--ci-agent-permissions", s["ci_agent_permissions"]]
    if s["git_provider"]:
        argv += ["--git-provider", s["git_provider"]]
    if s["docs_base_url"]:
        argv += ["--docs-base-url", s["docs_base_url"]]
    if s["training"]:
        argv.append("--training-mode")
    if PYTHON_CMD:
        argv += ["--python-cmd", PYTHON_CMD]
    return argv


def bulk_update(src_dir, hist, marked=None, only=None):
    """A kipipált (`marked` = None: minden frissíthető) ágensek újratelepítése a saját
    beállításaikkal. Ütköző vagy helyben módosított keretfájlnál, régi naplónál és (jelölés
    nélkül) a forrásnál újabb verziónál az ágens kimarad; a végén az összesítés. A kilépési
    kód 0, ha minden kijelölt frissült, 1, ha valamelyik kimaradt vagy hibázott."""
    import subprocess
    projects, _, src_version = discover(src_dir, hist, only)
    if only is not None and not projects:
        print(f"  Error: no ale-spec installation in {only}.")
        return 1
    updated, skipped = [], []
    for p in projects:
        for a in p["agents"]:
            label = f"{p['path']} · {a['platform']}"
            if marked is not None and a["id"] not in marked:
                continue
            if a["old"]:
                skipped.append((label, "old installation, its settings are unknown — run option 3"))
                continue
            if marked is None and a["newer"]:
                skipped.append((label, f"newer than the source: {a['version']} > {src_version}"))
                continue
            argv = _helper_argv(src_dir, p["path"], a["settings"])
            plan = subprocess.run(argv + ["--plan"], capture_output=True, text=True,
                                  encoding="utf-8", errors="replace")
            summary = next((ln for ln in reversed(plan.stdout.splitlines()) if ln.startswith("PLAN ")), "")
            fields = dict(x.split("=", 1) for x in summary.split()[1:] if "=" in x)
            if plan.returncode != 0 or not summary:
                skipped.append((label, "error: " + (plan.stdout + plan.stderr).strip().splitlines()[-1]
                                if (plan.stdout + plan.stderr).strip() else "error"))
                continue
            if fields.get("legacy", "0") != "0":
                skipped.append((label, "old installation (no file list) — run option 3"))
                continue
            if fields.get("conflicts", "0") != "0" or fields.get("modified", "0") != "0":
                skipped.append((label, "conflict — run option 3"))
                continue
            print(f"  ▸ {label}")
            run = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8", errors="replace")
            out = (run.stdout + run.stderr).strip().splitlines()
            if run.returncode != 0 or "Success" not in out:
                skipped.append((label, "error: " + (out[-1] if out else f"exit {run.returncode}")))
                continue
            line = next((ln.strip() for ln in out if ln.strip().startswith("ale-spec version:")), "")
            print(f"    {line or 'updated'}")
            updated.append(label)
    print("")
    print(f"  {len(updated)} updated, {len(skipped)} skipped")
    for label, why in skipped:
        print(f"    - {label}: {why}")
    return 0 if not skipped else 1


def _parse_marked(rest):
    """A `--marked=a,b` / `--marked a,b` / `--cursor N` / `--row N` / `--mode m` / `--path p`
    kapcsolók (a Windows PowerShell 5.1 az üres argumentumot eldobja: az egybeírt alak)."""
    opts = {"marked": None, "cursor": None, "row": None, "mode": "update", "path": None}
    while rest:
        arg = rest[0]
        if arg.startswith("--marked="):
            opts["marked"] = {x for x in arg.split("=", 1)[1].split(",") if x}
            rest = rest[1:]
            continue
        if arg == "--marked" and (len(rest) == 1 or rest[1].startswith("--")):
            opts["marked"] = set()
            rest = rest[1:]
            continue
        if len(rest) < 2:
            raise ValueError(arg)
        if arg == "--marked":
            opts["marked"] = {x for x in rest[1].split(",") if x}
        elif arg in ("--cursor", "--row") and rest[1].isdigit():
            opts[arg[2:]] = int(rest[1])
        elif arg == "--mode" and rest[1] in ("update", "select", "project"):
            opts["mode"] = rest[1]
        elif arg == "--path":
            opts["path"] = rest[1]
        else:
            raise ValueError(arg)
        rest = rest[2:]
    return opts


def history_main(argv):
    """`install-helper.py --history <parancs> <history-fájl> …` — a telepítő listája és fája
    (a `install.sh` / `install.ps1` közös logikája; a billentyűt a shell olvassa).

      last <hist>                         a legutóbbi útvonal (üres, ha nincs)
      add <hist> <path>                   a listára, legutóbbiként
      forget <hist> <path>                le a listáról, ha a projektben nem maradt ágens
      scan <hist> <src>                   felderítés: a törölt sorok egyszer, `HISTORY live=<n>`
      rows <hist> <src> --mode m          a sorok száma és a kezdő jelölés: `ROWS n=<n> marked=<a,b>`
      draw <hist> <src> --mode m --marked=… --cursor N
      toggle <hist> <src> --mode m --marked=… --row N   → `MARKED <a,b>` (üzenet: `MSG <szöveg>`)
      pick <hist> <src> --row N           a 3-as pont választása: `PICK path=<…> platform=<…>` vagy `PICK path=`
      settings <hist> <src> <path> <platform>   az ágens beállításai `KEY=érték` sorokban
      training <hist> <src> --marked=…    a kipipált gyakorló módú ágensek: `TRAINING <path> · <platform>`
      update <hist> <src> [--marked=…] [--path p]   a tömeges újratelepítés (jelölés nélkül: mind)"""
    try:
        sys.stdout.reconfigure(line_buffering=True)
    except (AttributeError, ValueError):
        pass
    usage = "Usage: install-helper.py --history last|add|forget|scan|rows|draw|toggle|pick|settings|update <history> …"
    if len(argv) < 2:
        print(usage)
        return 2
    cmd, hist, rest = argv[0], argv[1], argv[2:]
    if cmd == "last" and not rest:
        _, last = history_read(hist)
        if last:
            print(last)
        return 0
    if cmd in ("add", "forget") and len(rest) == 1:
        (history_add if cmd == "add" else history_forget)(hist, rest[0])
        return 0
    if not rest:
        print(usage)
        return 2
    src_dir, rest = rest[0], rest[1:]
    if cmd == "scan" and not rest:
        projects, deleted, _ = discover(src_dir, hist)
        for path in deleted:
            print(f"  - {path}: -> deleted")
        if deleted:
            paths, last = history_read(hist)
            gone = {_norm_path(p) for p in deleted}
            keep = [p for p in paths if _norm_path(p) not in gone]
            if last and _norm_path(last) in gone:
                last = keep[-1] if keep else None
            history_write(hist, keep, last)
        print(f"HISTORY live={len(projects)}")
        return 0
    if cmd == "settings" and len(rest) == 2:
        path, platform = rest
        for rel, reg in load_registries(path).items():
            if (reg.get("platform") or "") != platform:
                continue
            s = agent_settings(path, reg)
            if s is None:
                print("OLD=1")
                return 0
            for key in ("prompt_lang", "project_lang", "git_provider", "sdd_mode", "ci_agent",
                        "ci_agent_command", "ci_agent_permissions"):
                print(f"{key.upper()}={s[key]}")
            print(f"TRAINING={1 if s['training'] else 0}")
            return 0
        print(f"Error: no {platform} installation in {path}.")
        return 1
    try:
        opts = _parse_marked(rest)
    except ValueError as exc:
        print(f"Unknown argument: {exc}")
        return 2
    if cmd == "update":
        return bulk_update(src_dir, hist, opts["marked"], opts["path"])
    projects, _, src_version = discover(src_dir, hist)
    marked = opts["marked"] if opts["marked"] is not None else default_marked(projects)
    if cmd == "rows":
        print(f"ROWS n={len(cursor_rows(projects, opts['mode']))} marked={','.join(sorted(marked))}")
        return 0
    if cmd == "draw":
        draw_tree(projects, opts["mode"], marked, opts["cursor"], src_version)
        return 0
    if cmd == "training":
        # A 2-es pont indítás előtti kérdéséhez: a kipipáltak közül a gyakorló módú ágensek
        # (a tömeges frissítés a saját beállításukkal, vagyis gyakorló módban telepíti újra őket).
        for p in projects:
            for a in p["agents"]:
                if a["id"] in marked and not a["old"] and a["settings"]["training"]:
                    print(f"TRAINING {p['path']} · {a['platform']}")
        return 0
    if cmd == "toggle" and opts["row"]:
        new, msg = toggle_marked(projects, opts["mode"], marked, opts["row"])
        print(f"MARKED {','.join(sorted(new))}")
        if msg:
            print(f"MSG {msg}")
        return 0
    if cmd == "pick" and opts["row"]:
        mode = opts["mode"] if opts["mode"] in ("select", "project") else "select"
        rows, stops = tree_rows(projects, mode), cursor_rows(projects, mode)
        if not 1 <= opts["row"] <= len(stops):
            print("PICK none")
            return 0
        kind, i, j = rows[stops[opts["row"] - 1]]
        if kind == "path":
            print("PICK path=")
        elif kind == "agent":
            a = projects[i]["agents"][j]
            print(f"PICK path={projects[i]['path']}\tplatform={a['platform']}")
        elif kind == "project":
            print(f"PICK path={projects[i]['path']}")
        else:
            print("PICK none")
        return 0
    print(usage)
    return 2


def _parse_ci_flags(argv):
    """A három CI-flag kiemelése a pozicionális argumentumok közül.

    NEVESÍTETT flagek, nem pozicionálisak: a nyelvi argumentumok után egy
    hatodik-hetedik-nyolcadik pozíció már nem olvasható — és a `--ci-agent-command`
    értéke szabad szöveg, amit egy pozíció csendben félrevinne."""
    global SDD_MODE, CI_AGENT, CI_AGENT_COMMAND, CI_AGENT_PERMISSIONS, DOCS_BASE_URL, DOCS_URL_TEMPLATE
    global GIT_PROVIDER
    global MODE, PLAN_ONLY, ON_MODIFIED, ON_CONFLICT, PYTHON_CMD, ON_COPILOT_SETTINGS
    global TRAINING_MODE, DEFAULT_AGENT
    rest, i = [], 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--training-mode":
            TRAINING_MODE = True
            i += 1
            continue
        if arg == "--default-agent":
            value = argv[i + 1].strip().lower() if i + 1 < len(argv) else ""
            if value not in DEFAULT_AGENTS:
                print(f"Error: the value of {arg}: {' | '.join(DEFAULT_AGENTS)} (got: '{value}').")
                sys.exit(1)
            DEFAULT_AGENT = value
            i += 2
            continue
        if arg in ("--plan", "--uninstall"):
            if arg == "--plan":
                PLAN_ONLY = True
            else:
                MODE = "uninstall"
            i += 1
            continue
        if arg == "--on-copilot-settings":
            allowed = ("keep", "overwrite", "overwrite-project")
            value = argv[i + 1].strip().lower() if i + 1 < len(argv) else ""
            if value not in allowed:
                print(f"Error: the value of {arg}: {' | '.join(allowed)} (got: '{value}').")
                sys.exit(1)
            ON_COPILOT_SETTINGS = value
            i += 2
            continue
        if arg in ("--on-modified", "--on-conflict"):
            if i + 1 >= len(argv):
                print(f"Error: {arg} is missing its value.")
                sys.exit(1)
            value = argv[i + 1].strip().lower()
            allowed = ("overwrite", "keep") if arg == "--on-modified" else ("skip",)
            if value not in allowed:
                print(f"Error: the value of {arg}: {' | '.join(allowed)} (got: '{value}').")
                sys.exit(1)
            if arg == "--on-modified":
                ON_MODIFIED = value
            else:
                ON_CONFLICT = value
            i += 2
            continue
        if arg == "--python-cmd":
            if i + 1 >= len(argv) or not argv[i + 1].strip():
                print(f"Error: {arg} is missing its value.")
                sys.exit(1)
            PYTHON_CMD = " ".join(argv[i + 1].split())
            i += 2
            continue
        if arg in ("--sdd-mode", "--ci-agent", "--ci-agent-command", "--ci-agent-permissions",
                   "--docs-base-url", "--docs-url-template", "--git-provider"):
            if i + 1 >= len(argv):
                print(f"Error: {arg} is missing its value.")
                sys.exit(1)
            value = argv[i + 1]
            if arg == "--sdd-mode":
                SDD_MODE = value.strip().lower()
            elif arg == "--ci-agent":
                CI_AGENT = value.strip().lower()
            elif arg == "--ci-agent-permissions":
                CI_AGENT_PERMISSIONS = value.strip().lower()
            elif arg == "--docs-base-url":
                DOCS_BASE_URL = value.strip()
            elif arg == "--docs-url-template":
                DOCS_URL_TEMPLATE = value.strip()
            elif arg == "--git-provider":
                GIT_PROVIDER = value.strip().lower()
            else:
                CI_AGENT_COMMAND = value
            i += 2
            continue
        rest.append(arg)
        i += 1
    return rest


def _validate_docs_flags():
    """A link-sablonban csak a négy helyőrző állhat — egy elgépelt `{…}` minden
    telepített linket elrontana, és csak a felhasználó kattintásánál derülne ki."""
    import string
    if not DOCS_URL_TEMPLATE:
        if not re.match(r"^https?://", DOCS_BASE_URL):
            print(f"Error: --docs-base-url is not an http(s) URL: '{DOCS_BASE_URL}'")
            sys.exit(1)
        return
    try:
        fields = [f for _t, f, _s, _c in string.Formatter().parse(DOCS_URL_TEMPLATE) if f is not None]
    except ValueError as exc:
        print(f"Error: --docs-url-template is malformed: {exc}")
        sys.exit(1)
    unknown = sorted(set(fields) - set(DOCS_TEMPLATE_FIELDS))
    if unknown:
        print("Error: --docs-url-template contains an unknown placeholder: "
              + ", ".join("{" + u + "}" for u in unknown)
              + " (allowed: " + ", ".join("{" + f + "}" for f in DOCS_TEMPLATE_FIELDS) + ")")
        sys.exit(1)


def _validate_ci_flags():
    """A hibát ITT kell elkapni, nem éles PR-en."""
    if SDD_MODE not in SUPPORTED_SDD_MODES:
        print(f"Error: unknown SDD mode: '{SDD_MODE}' "
              f"(supported: {', '.join(SUPPORTED_SDD_MODES)})")
        sys.exit(1)
    if GIT_PROVIDER == "azure":
        print("Error: Azure DevOps is not implemented yet.")
        sys.exit(1)
    if GIT_PROVIDER and GIT_PROVIDER not in SUPPORTED_GIT_PROVIDERS:
        print(f"Error: unknown git provider: '{GIT_PROVIDER}' "
              f"(supported: {', '.join(SUPPORTED_GIT_PROVIDERS)})")
        sys.exit(1)
    if SDD_MODE == "centralized" and GIT_PROVIDER and GIT_PROVIDER not in CENTRALIZED_GIT_PROVIDERS:
        print(f"Error: centralized SDD needs GitHub or GitLab (got: '{GIT_PROVIDER}').")
        sys.exit(1)

    if TRAINING_MODE and SDD_MODE == "centralized" and CI_AGENT != "none":
        print("Error: --training-mode with --sdd-mode centralized only works with --ci-agent none "
              "(ale-spec does not run on CI).")
        sys.exit(1)

    global CI_AGENT_PERMISSIONS
    if SDD_MODE != "centralized":
        if CI_AGENT:
            print("Error: --ci-agent only makes sense with `--sdd-mode centralized` "
                  "(on the isolated path the CI runs no skill).")
            sys.exit(1)
        if CI_AGENT_PERMISSIONS:
            print("Error: --ci-agent-permissions only makes sense with `--sdd-mode centralized "
                  "--ci-agent antigravity`.")
            sys.exit(1)
        return

    if not CI_AGENT:
        print("Error: with `--sdd-mode centralized` --ci-agent is REQUIRED "
              f"(supported: {', '.join(SUPPORTED_CI_AGENTS + (CI_AGENT_NONE,))}).")
        sys.exit(1)
    if CI_AGENT not in SUPPORTED_CI_AGENTS + (CI_AGENT_NONE,):
        print(f"Error: unknown CI agent: '{CI_AGENT}' "
              f"(supported: {', '.join(SUPPORTED_CI_AGENTS + (CI_AGENT_NONE,))}).")
        sys.exit(1)
    if CI_AGENT == CI_AGENT_NONE and CI_AGENT_COMMAND.strip():
        print("Error: --ci-agent-command only makes sense with `--ci-agent command` "
              "(with `none`, ale-spec does not run on CI).")
        sys.exit(1)
    # Az engedély-mód csak az `antigravity` ágé: a többi ág az engedélyeit a saját
    # parancsában adja (`--allowedTools`, `--force`, `--allow-all-tools`).
    if CI_AGENT_PERMISSIONS and CI_AGENT != "antigravity":
        print(f"Error: --ci-agent-permissions only makes sense with `--ci-agent antigravity` "
              f"(the '{CI_AGENT}' branch grants its permissions in its own command).")
        sys.exit(1)
    if CI_AGENT == "antigravity":
        CI_AGENT_PERMISSIONS = CI_AGENT_PERMISSIONS or "rules"
        if CI_AGENT_PERMISSIONS not in SUPPORTED_CI_AGENT_PERMISSIONS:
            print(f"Error: unknown --ci-agent-permissions: '{CI_AGENT_PERMISSIONS}' "
                  f"(supported: {', '.join(SUPPORTED_CI_AGENT_PERMISSIONS)}).")
            sys.exit(1)
        if CI_AGENT_PERMISSIONS == "skip":
            print("  Warning: --ci-agent-permissions skip — `agy` approves every tool call "
                  "(--dangerously-skip-permissions). Only on a disposable, isolated runner, "
                  "with a narrow set of secrets; an instruction hidden in PR content could run anything.",
                  file=sys.stderr)
    if CI_AGENT == "command" and not CI_AGENT_COMMAND.strip():
        print("Error: with `--ci-agent command` --ci-agent-command is REQUIRED "
              "(the template contains the `{prompt}` placeholder).")
        sys.exit(1)
    if CI_AGENT_COMMAND.strip() and "{prompt}" not in CI_AGENT_COMMAND:
        print("Error: the --ci-agent-command template has no `{prompt}` placeholder — "
              "without it the agent would not receive the skill call.")
        sys.exit(1)


def main():
    global PROMPT_LANG, PROJECT_LANG, CI_AGENT_MODEL, CI_AGENT_EFFORT, COLLECT, COLLECT_ROOT, PLAN_OUT
    global COPILOT_SETTINGS_ENTRY, PLATFORM_CI_AGENT, PYTHON_CMD

    # Az `install-plugin.sh` / `.ps1` magja (a keret telepítésétől független hívás).
    if sys.argv[1:2] == ["--plugin"]:
        sys.exit(plugin_main(sys.argv[2:]))
    # A telepítő listája (`history`) és a 2-es / 3-as pont fája — a két shell közös logikája.
    if sys.argv[1:2] == ["--history"]:
        rest = sys.argv[2:]
        if "--python-cmd" in rest:
            k = rest.index("--python-cmd")
            PYTHON_CMD = rest[k + 1] if k + 1 < len(rest) else ""
            rest = rest[:k] + rest[k + 2:]
        sys.exit(history_main(rest))

    # A shell lekérdezése a menük előtt: csak olvas, a többi kapcsolót nem nézi.
    if sys.argv[1:2] == ["--check-prereqs"]:
        check_prereqs(sys.argv[2:])
        return

    if sys.argv[1:2] == ["--print-git-provider"]:
        if len(sys.argv) != 4:
            print("Usage: install-helper.py --print-git-provider <dest_path> <platform>")
            sys.exit(1)
        print_git_provider(sys.argv[2], sys.argv[3])
        return

    argv = _parse_ci_flags(sys.argv[1:])
    if PLAN_ONLY:
        PLAN_OUT, sys.stdout = sys.stdout, sys.stderr

    if len(argv) < 3:
        print("Usage: install-helper.py <platform> <src_dir> <dest_path> "
              "[prompt_lang] [project_lang] "
              "[--sdd-mode isolated|centralized] [--ci-agent <name>] "
              "[--ci-agent-command <template>] [--ci-agent-permissions rules|skip] "
              "[--git-provider github|gitlab|bitbucket-cloud|bitbucket-server|local] "
              "[--training-mode] "
              "[--plan] [--uninstall] [--on-modified overwrite|keep] [--on-conflict skip]")
        sys.exit(1)

    platform = argv[0]
    src_dir = argv[1]
    dest_path = argv[2]

    # A két nyelvi argumentum OPCIONÁLIS: hiányában `hu`/`hu`, tehát a régi,
    # 3-argumentumos hívás (és a telepített kimenet) változatlan marad.
    if len(argv) > 3:
        PROMPT_LANG = argv[3].strip().lower()
    if len(argv) > 4:
        PROJECT_LANG = argv[4].strip().lower()

    _validate_ci_flags()
    _validate_docs_flags()

    for label, lang in (("prompt", PROMPT_LANG), ("project", PROJECT_LANG)):
        if lang not in SUPPORTED_LANGS:
            print(f"Error: unknown {label} language: '{lang}' "
                  f"(supported: {', '.join(SUPPORTED_LANGS)})")
            sys.exit(1)

    # A prompt-nyelvhez tartozó forrás-fa létezés-ellenőrzése: jobb itt
    # megállni, mint egy üres skills/ mappával "sikeresen" telepíteni.
    for d in (skills_src_dir(src_dir), agents_src_dir(src_dir)):
        if not d.is_dir():
            print(f"Error: the source folder for the prompt language '{PROMPT_LANG}' "
                  f"does not exist: {d}")
            sys.exit(1)

    if (PROMPT_LANG, PROJECT_LANG) != ("hu", "hu") and MODE == "install" and not PLAN_ONLY:
        print(f"  Languages — prompt: {PROMPT_LANG.upper()}, "
              f"project: {PROJECT_LANG.upper()}")
    
    models_path = Path(src_dir) / "prompts/models.json"
    if not models_path.exists():
        print(f"Error: models.json not found at {models_path}")
        sys.exit(1)
        
    with open(models_path, 'r', encoding='utf-8') as f:
        models = json.load(f)

    if SDD_MODE == "centralized":
        CI_AGENT_MODEL, CI_AGENT_EFFORT = ci_agent_config(models, CI_AGENT)
    if MODE == "install":
        _m, _e = ci_agent_values(models, PLATFORM_CI_SECTION[platform])
        PLATFORM_CI_AGENT = {"model": _m or None, "effort": _e or None}
        check_default_agent(dest_path, platform)

    if MODE == "uninstall" and registry_rel(platform) in load_registries(dest_path):
        uninstall(dest_path, platform, PLAN_ONLY)
        return

    # 1. Gyűjtés: a keret minden fájlja a `write_tracked()`-en át, írás nélkül. Nyilvántartás
    # nélküli eltávolításnál is: a gyűjtött lista dönti el, áll-e régi telepítés a projektben.
    COLLECT, COLLECT_ROOT = {}, os.path.abspath(dest_path)
    if platform == "antigravity":
        process_antigravity(src_dir, dest_path, models)
    elif platform == "antigravity-legacy":
        if not PLAN_ONLY and MODE == "install":
            print("  Warning: `antigravity-legacy` (agent.json) is deprecated — from agy "
                  "1.2.11 the CLI does not load it, the subagents will not be callable.",
                  file=sys.stderr)
        process_antigravity(src_dir, dest_path, models, legacy=True)
    elif platform == "claude":
        process_claude(src_dir, dest_path, models)
    elif platform == "copilot":
        process_copilot(src_dir, dest_path, models)
    elif platform == "cursor":
        process_cursor(src_dir, dest_path, models)
    elif platform == "codex":
        process_codex(src_dir, dest_path, models)
    else:
        print(f"Error: Unknown platform {platform}")
        sys.exit(1)

    # A `.ci/` a projekt GYÖKERÉBE megy, nem az ágens-mappába (CE13) — ezért
    # a platform-ág UTÁN, egyszer, platformfüggetlenül.
    copy_ci_scripts(src_dir, dest_path)
    write_cli_entry(src_dir, dest_path)
    refresh_alespec_readmes(src_dir, dest_path)
    install_alespec_docs(src_dir, dest_path)
    new_files, COLLECT = COLLECT, None
    if MODE == "uninstall":
        uninstall(dest_path, platform, PLAN_ONLY, new_files)
        return

    # 2. Összevetés a projekttel és a nyilvántartásokkal; `--plan` mellett csak a lista.
    plan = compute_plan(dest_path, platform, new_files)
    own_registry = load_registries(dest_path).get(registry_rel(platform))
    copilot = (copilot_settings_plan(dest_path, models, own_registry) if platform == "copilot"
               else None)
    if PLAN_ONLY:
        print_plan(dest_path, plan, platform, copilot)
        return
    if plan["legacy"]:
        PLAN_OUT = sys.stderr
        print_plan(dest_path, plan, platform, copilot)
        sys.exit(3)

    # 3. Kiírás a döntések szerint; utána a projekt- és a közös fájlok.
    files = apply_plan(dest_path, platform, new_files, plan, ON_MODIFIED, ON_CONFLICT)
    sync_git_provider(dest_path, platform)
    setup_secrets(src_dir, dest_path, platform)
    write_default_agent(dest_path, platform)
    setup_agent_gitignore(dest_path, platform, new_files)
    setup_hooks(src_dir, dest_path)
    if platform == "copilot":
        COPILOT_SETTINGS_ENTRY = apply_copilot_settings(dest_path, models, own_registry,
                                                        ON_COPILOT_SETTINGS)
    for step in AFTER_INSTALL:
        step()
    if own_registry and own_registry.get("training_mode") and not TRAINING_MODE:
        print("Training mode: OFF — the full 02–05, quick-flow, 07-validate and validate-quick-flow are "
              "installed again (the training warnings already in the project files stay).")
    print_install_version(src_dir, write_install_info(src_dir, dest_path, platform, files))

    print("Success")

if __name__ == "__main__":
    main()
